import datetime
import logging
import uuid
import re
from typing import List, Tuple

from concurrent.futures import ThreadPoolExecutor, as_completed

from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import Settings, get_settings
from app.utils.utils_funcs import (
    _upsert_batch,
    fetch_page,
    get_abstract,
    se_task_patterns,
    tokenize,
    lemmatize_sentence,
    se_tasks,
    lemmatized_se_tasks,
)

settings: Settings = get_settings()
log = logging.getLogger('uvicorn')

#
# ─── Build “lemmatized token tuple” → “full titlecase task” map ───────────────
#
token_tuple_to_task: dict[Tuple[str, ...], str] = {}
for tasks_group, lemma_group in zip(se_tasks, lemmatized_se_tasks):
    for full_task, lemma_tokens in zip(tasks_group, lemma_group):
        key = tuple(tok.strip().lower() for tok in lemma_tokens)
        token_tuple_to_task[key] = full_task.strip()


def extract_se_tasks_from_abstract(abstract: str) -> List[str]:
    """
    1) Tokenize & lemmatize the abstract text.
    2) Join into a space-separated string.
    3) Use se_task_patterns to find full titlecase matches.
    Returns a list of raw titlecase phrases (possibly lemmatized).
    """
    if not isinstance(abstract, str) or not abstract.strip():
        return ["_no_abstract_"]

    tokens = tokenize(abstract)
    lemmas = lemmatize_sentence(tokens)
    text = " ".join(lemmas)
    found = [phrase for phrase, pat in se_task_patterns if pat.search(text)]
    return found or ["_no_se_tasks_"]


def process_model_abstract(model_meta: dict) -> List[Tuple[str, str]]:
    """
    Given a single HF model metadata dict:
    1) Fetch its arXiv abstract (or return (“mid”,”_no_abstract_”)),
    2) Run extract_se_tasks_from_abstract → raw titlecase phrases,
    3) For each phrase, split into tokens (whitespace/hyphen/slash), lowercase,
       look up token_tuple_to_task to recover exact full titlecase,
       then force Title Case,
    4) If none map, fallback to ["_no_se_tasks_"],
    5) Join with ", " and return [(model_id, joined_string)].
    """
    mid = model_meta["modelId"]
    abstract = get_abstract(mid)
    if not abstract:
        return [(mid, "_no_abstract_")]

    raw_phrases = extract_se_tasks_from_abstract(abstract)
    normalized: List[str] = []

    for phrase in raw_phrases:
        # Break into tokens (whitespace, hyphens, slashes)
        tokens = re.split(r'[\s\-\/]+', phrase.lower())
        tokens = [t for t in tokens if t]
        key = tuple(tokens)
        full_title = token_tuple_to_task.get(key)
        if full_title:
            # Force Title Case on each recovered phrase:
            normalized.append(full_title.title())

    if not normalized:
        normalized = ["_no_se_tasks_"]

    joined = ", ".join(normalized)
    log.info(f"For model {mid}, normalized abstract‐tasks (Title-Cased): {normalized}")
    return [(mid, joined)]


@retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=1, max=10))
async def get_models_abstract_tasks(run_id: uuid.UUID, cutoff: datetime.datetime):
    """
    ETL pipeline for arXiv‐abstract based SE‐task matching:
    1) Page through HF models (filter newer than cutoff)
    2) In parallel, process each model to extract normalized tasks
    3) Upsert into hf_models_raw with run_id, skipping duplicates
    """
    next_url = "https://huggingface.co/api/models?sort=createdAt&direction=-1"
    batch: List[Tuple[str, str]] = []

    while next_url:
        resp = fetch_page(next_url)
        models = resp.json()

        new_models = []
        stop_early = False
        for m in models:
            created = m.get("createdAt")
            if created:
                try:
                    ts = datetime.datetime.strptime(created, "%Y-%m-%dT%H:%M:%S.%fZ") \
                        .replace(tzinfo=datetime.timezone.utc)
                except ValueError:
                    ts = datetime.datetime.strptime(created, "%Y-%m-%dT%H:%M:%SZ") \
                        .replace(tzinfo=datetime.timezone.utc)

                if ts <= cutoff:
                    stop_early = True
                    break

            new_models.append(m)

        if not new_models:
            break

        # Advance pagination
        links = resp.headers.get("Link", "")
        next_url = None
        for part in links.split(","):
            if 'rel="next"' in part:
                next_url = part.split(";")[0].strip("<>")
                break

        log.info(f"Abstract-ETL: fetched {len(models)} models, {len(new_models)} ≥ cutoff")

        with ThreadPoolExecutor() as exe:
            futures = [exe.submit(process_model_abstract, m) for m in new_models]
            for f in as_completed(futures):
                batch.extend(f.result())
                if len(batch) >= 500:
                    await _upsert_batch(batch, run_id)
                    batch.clear()

        if stop_early:
            break

    if batch:
        await _upsert_batch(batch, run_id)


