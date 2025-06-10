import logging
import re
from typing import List, Tuple
import uuid
import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

import nltk
from nltk.corpus import wordnet as wn

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import Settings, get_settings

from app.utils.utils_funcs import (
    _upsert_batch,
    fetch_page,
    se_task_patterns,
    tokenize,
    lemmatize_sentence,
    HEADERS,
    SESSION,
    se_tasks,
    lemmatized_se_tasks,
)

log = logging.getLogger("uvicorn")

settings: Settings = get_settings()

nltk.download("punkt")
nltk.download("wordnet")
nltk.download("averaged_perceptron_tagger_eng")
wn.ensure_loaded()

token_tuple_to_task: dict[Tuple[str, ...], str] = {}

for tasks_group, lemma_group in zip(se_tasks, lemmatized_se_tasks):
    for full_task, lemma_tokens in zip(tasks_group, lemma_group):
        # Normalize lemma tokens to lowercase and strip
        key = tuple(tok.strip().lower() for tok in lemma_tokens)
        token_tuple_to_task[key] = full_task.strip()


def extract_se_tasks(readme: str) -> List[str]:
    """
    Lemmatize and scan README text for any matching SE task phrases.
    """
    tokens = tokenize(readme)
    lemmas = lemmatize_sentence(tokens)
    text = " ".join(lemmas)
    found = [phrase for phrase, pat in se_task_patterns if pat.search(text)]
    return found or ["_no_se_tasks_"]


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=5),
    reraise=True,
    retry=(
        lambda e: isinstance(
            e,
            (
                requests.exceptions.SSLError,
                requests.exceptions.ConnectionError,
                requests.exceptions.Timeout,
            ),
        )
    ),
)
def fetch_readme_raw(model_id: str) -> str:
    url = f"https://huggingface.co/{model_id}/raw/main/README.md"
    log.debug(f"Fetching README for {model_id}…")
    resp = SESSION.get(url, headers=HEADERS, timeout=(5, 10))
    log.debug(f"…got HTTP {resp.status_code} in {resp.elapsed.total_seconds()}s")
    resp.raise_for_status()
    return resp.text


def get_readme(model_id: str) -> Tuple[str, str, str]:
    """
    Attempts to retrieve the README.md file of a given Hugging Face model.

    Args:
        model_id (str): The ID of the model on Hugging Face.

    Returns:
        tuple: A tuple containing the model ID, the README content (or None),
               and a status string describing the availability of the README.
    """

    try:
        text = fetch_readme_raw(model_id).strip()
        if text:
            return model_id, text, "Available"
        return model_id, None, "Available but empty"
    except requests.exceptions.HTTPError as e:
        code = e.response.status_code
        status = "Not found" if code == 404 else f"HTTP {code}"
        return model_id, None, status
    except Exception as e:
        return model_id, None, f"Fetch error: {type(e).__name__}"


def process_single(model_meta) -> List[Tuple[str, str]]:
    """
    Given a model metadata dict, fetch its README and return exactly one
    (model_id, se_task_string) tuple, where se_task_string is one or more
    titlecase tasks joined by ", ". Internally, we:
      1) fetch the raw README (or record "_no_readme_"),
      2) run extract_se_tasks(readme) → a list of raw titlecase phrases,
      3) for each phrase, split into lemmatized tokens, look up token_tuple_to_task
         to recover the correct titlecase, and collect them,
      4) if no valid tasks are recovered, fallback to ["_no_se_tasks_"],
      5) finally, join with ", " and return [(model_id, joined_string)].
    """
    mid = model_meta["modelId"]
    _, readme_content, readme_status = get_readme(mid)

    if not readme_content:
        return [(mid, "_no_readme_")]

    # 1) Extract raw titlecase phrases from the lemmatized text
    raw_phrases = extract_se_tasks(readme_content)
    if not raw_phrases:
        raw_phrases = ["_no_se_tasks_"]

    normalized_tasks: List[str] = []
    for phrase in raw_phrases:
        # Tokenize the phrase by splitting on whitespace, hyphens, or slashes
        tokens = re.split(r"[\s\-\/]+", phrase.lower())
        tokens = [t for t in tokens if t]
        token_key = tuple(tokens)

        # Look up in token_tuple_to_task; if not found, skip
        full_title = token_tuple_to_task.get(token_key)
        if full_title:
            normalized_tasks.append(full_title)

    # If none of the raw_phrases were found in token_tuple_to_task, fallback:
    if not normalized_tasks:
        normalized_tasks = ["_no_se_tasks_"]

    joined = ", ".join(normalized_tasks)
    return [(mid, joined)]


# ────────── ETL entry point ──────────
@retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=1, max=10))
async def get_models_tasks(run_id: uuid.UUID, cutoff: datetime.datetime):
    """
    1) Page through HF models API
    2) Parallel-process each model to extract SE tasks
    3) Upsert into hf_models_raw tagged with run_id
    """
    next_url = "https://huggingface.co/api/models?sort=createdAt&direction=-1"
    # Only keep models created since the cutoff
    batch: list[tuple[str, str]] = []

    while next_url:
        resp = fetch_page(next_url)
        models = resp.json()

        # filter to only models created after cutoff
        new_models = []
        stop_early = False
        for m in models:
            created = m.get("createdAt")
            if not created:
                # no timestamp? assume “new”
                new_models.append(m)
                continue

            # parse strings like "2024-10-16T16:32:41.0000Z"
            try:
                ts = (
                    datetime.datetime.strptime(created, "%Y-%m-%dT%H:%M:%S.%fZ")
                    .replace(tzinfo=datetime.timezone.utc)
                )
            except ValueError:
                # fallback parsing without microseconds
                ts = (
                    datetime.datetime.strptime(created, "%Y-%m-%dT%H:%M:%SZ")
                    .replace(tzinfo=datetime.timezone.utc)
                )

            if ts > cutoff:
                new_models.append(m)
            else:
                # once we hit an older model, everything after is older
                stop_early = True
                break

        if not new_models:
            break  # nothing new this page

        # find next page link
        links = resp.headers.get("Link", "")
        next_url = None
        for part in links.split(","):
            if 'rel="next"' in part:
                next_url = part.split(";")[0].strip("<>")
                break

        # process only the slice of new models
        with ThreadPoolExecutor() as exe:
            futures = [exe.submit(process_single, m) for m in new_models]
            for f in as_completed(futures):
                batch.extend(f.result())
                if len(batch) >= 500:
                    await _upsert_batch(batch, run_id)
                    batch.clear()

        if stop_early:
            break

    if batch:
        await _upsert_batch(batch, run_id)

# ────────── Run as script ──────────
# if __name__ == "__main__":
#     rid = uuid.uuid4()
#     log.info(f"Starting HF fetch run {rid}")
#     get_models_tasks(rid)
#     log.info("Done.")