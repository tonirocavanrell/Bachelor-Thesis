# Access Hugging Face, extract SE tasks, and upsert into hf_models_raw.

import os
import logging
import json
import re
import string
import uuid
import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

import nltk
from nltk.corpus import wordnet
from nltk.corpus import wordnet as wn
from nltk.stem import WordNetLemmatizer

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from app.db import db
from app.models.mdl_staging_models import HFModelRaw
from app.config import Settings, get_settings

log = logging.getLogger('uvicorn')

settings: Settings = get_settings()

nltk.download('punkt')
nltk.download('averaged_perceptron_tagger_eng')
wn.ensure_loaded()

# Predefined SE activities (for reference)
se_activities = [
    "Requirements engineering",
    "Software design",
    "Software implementation",
    "Software quality assurance",
    "Software maintenance"
]  # :contentReference[oaicite:0]{index=0}

# Lemmatized SE task phrases grouped by activity
lemmatized_se_tasks = [
    [  # Requirements engineering
        ['anaphoric', 'ambiguity', 'treatment'],
        ['requirement', 'classification'],
        ['requirement', 'analysis', 'and', 'evaluation'],
        ['specification', 'generation'],
        ['coreference', 'detection'],
        ['requirement', 'elicitation'],
        ['specification', 'formalization'],
        ['traceability', 'automation'],
        ['use', 'case', 'generation'],
        ['requirement', 'engineering'],
        ['requirement', 'specification'],
        ['requirement', 'validation'],
        ['requirement', 'review'],
        ['requirement', 'management'],
        ['functional', 'requirement'],
        ['nonfunctional', 'requirement'],
        ['technology', 'constraint'],
        ['quality', 'of', 'service', 'constraint'],
        ['system', 'requirement'],
        ['software', 'requirement']
    ],
    [  # Software design
        ['gui', 'retrieval'],
        ['rapid', 'prototyping'],
        ['software', 'specification', 'synthesis'],
        ['system', 'design'],
        ['software', 'design'],
        ['high-level', 'design'],
        ['detailed', 'design'],
        ['model-based', 'design'],
        ['structural', 'design'],
        ['behavioural', 'design'],
        ['design', 'pattern'],
        ['design', 'rationale'],
        ['software', 'architecture'],
        ['architectural', 'decision']
    ],
    [  # Software implementation
        ['code', 'generation'],
        ['code', 'completion'],
        ['code', 'summarization'],
        ['code', 'search'],
        ['code', 'translation'],
        ['code', 'understanding'],
        ['api', 'inference'],
        ['program', 'synthesis'],
        ['api', 'recommendation'],
        ['code', 'edit'],
        ['code', 'representation'],
        ['code', 'comment', 'generation'],
        ['method', 'name', 'generation'],
        ['software', 'implementation']
    ],
    [  # Software quality assurance
        ['vulnerability', 'detection'],
        ['test', 'generation'],
        ['bug', 'localization'],
        ['verification'],
        ['test', 'automation'],
        ['fault', 'localization'],
        ['defect', 'detection'],
        ['static', 'analysis'],
        ['security', 'test'],
        ['cybersecurity']
    ],
    [  # Software maintenance
        ['program', 'repair'],
        ['code', 'clone', 'detection'],
        ['code', 'review'],
        ['debug'],
        ['bug', 'prediction'],
        ['patch', 'detection'],
        ['software', 'maintenance']
    ]
]  # :contentReference[oaicite:1]{index=1}

def precompile_se_task_patterns(lemmatized_se_tasks):
    """
    Build regex patterns for each lemmatized SE task phrase.
    """
    patterns = []
    for tasks in lemmatized_se_tasks:
        for task in tasks:
            phrase = " ".join(task)
            regex = re.compile(rf'\b{re.escape(phrase)}\b', flags=re.IGNORECASE)
            patterns.append((phrase, regex))
    return patterns

se_task_patterns = precompile_se_task_patterns(lemmatized_se_tasks)

SESSION = requests.Session()
HEADERS = {
    "Authorization": f"Bearer {settings.hf_access_token}",
    "User-Agent": "python-requests/get_mdls_tasks_db",
}

@retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=1, max=10))
def fetch_page(url: str) -> requests.Response:
    """
    Fetch a single page of Hugging Face models, with retry on failure.
    """
    resp = SESSION.get(url, headers=HEADERS)
    resp.raise_for_status()
    return resp


# Initialize lemmatizer and punctuation set
wnl = WordNetLemmatizer()
punct = set(string.punctuation)

# Lemmatization cache for efficiency
lemma_cache = {}


def tokenize(text: str) -> list[str]:
    tokens = nltk.word_tokenize(text, preserve_line=True)
    return [w.lower() for w in tokens if not all(c in string.punctuation for c in w)]

def lemmatize(pair) -> str:
    word, tag = pair
    pos = {"N": wordnet.NOUN, "V": wordnet.VERB, "J": wordnet.ADJ,
           "R": wordnet.ADV}.get(tag[0].upper(), wordnet.NOUN)

    if word in lemma_cache:
        return lemma_cache[word]

    lemma = wnl.lemmatize(word, pos)
    lemma_cache[word] = lemma
    return lemma

def lemmatize_sentence(words) -> list[str]:
    return [lemmatize(p) for p in nltk.pos_tag(words)]

def extract_se_tasks(readme: str) -> list[str]:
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
    retry=(lambda e: isinstance(e, (requests.exceptions.SSLError,
                                    requests.exceptions.ConnectionError,
                                    requests.exceptions.Timeout)))
)
def fetch_readme_raw(model_id: str) -> str:
    url = f"https://huggingface.co/{model_id}/raw/main/README.md"
    log.debug(f"Fetching README for {model_id}…")
    resp = SESSION.get(url, headers=HEADERS, timeout=(5,10))
    log.debug(f"…got HTTP {resp.status_code} in {resp.elapsed.total_seconds()}s")
    resp.raise_for_status()
    return resp.text


def get_readme(model_id):
    """
    Attempts to retrieve the README.md file of a given Hugging Face model.

    Args:
        model_id (str): The ID of the model on Hugging Face.

    Returns:
        tuple: A tuple containing the model ID, the README content (or None), and a status string describing the availability of the README.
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


def process_single(model_meta) -> list[tuple[str,str]]:
    """
    Given a model metadata dict, fetch its README and return (model_id, se_task) pairs.
    """
    mid = model_meta["modelId"]
    
    _, readme_content, readme_status = get_readme(mid)
    
    if not readme_content:
        # no README → record a single “no_readme” task
        return [(mid, "_no_readme_")]

    # find all tasks
    tasks = extract_se_tasks(readme_content)
    if not tasks:
        # fallback if your checker ever returns []
        return [(mid, "_no_se_tasks_")]

    # if you want to store them all in one cell, join them:
    joined = ", ".join(tasks)
    return [(mid, joined)]

async def _upsert_batch(pairs: list[tuple[str,str]], run_id: uuid.UUID):
    """
    Upsert a batch of (model_id, se_task) into hf_models_raw.
    """
    now = datetime.datetime.now()
    
    for model_id, se_task in pairs:
        stmt = select(HFModelRaw).where(
            HFModelRaw.model_id == model_id,
            HFModelRaw.se_task == se_task
        )
        response = await db.session.execute(stmt)
        response = response.scalars().first()
        if not response:
            db.session.add(HFModelRaw(
                model_id=model_id,
                se_task=se_task,
                fetched_at=now,
                run_id=run_id
            ))
        else:
            print(f"Model {model_id} with task {se_task} already exists, skipping upsert.")
    try:
        await db.session.commit()
    except IntegrityError:
        db.session.rollback()

# ────────── ETL entry point ──────────
@retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=1, max=10))
async def get_models_tasks(run_id: uuid.UUID):
    """
    1) Page through HF models API
    2) Parallel-process each model to extract SE tasks
    3) Upsert into hf_models_raw tagged with run_id
    """
    next_url = "https://huggingface.co/api/models?sort=createdAt&direction=-1"
    # Only keep models created since 24h ago
    cutoff = datetime.datetime(2024, 10, 19, tzinfo=datetime.timezone.utc)
    batch: list[tuple[str, str]] = []

    while next_url:
        resp = fetch_page(next_url)
        models = resp.json()

        # filter to only models created after 2024-10-19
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
                ts = datetime.datetime.strptime(created, "%Y-%m-%dT%H:%M:%S.%fZ") \
                          .replace(tzinfo=datetime.timezone.utc)
            except ValueError:
                # fallback parsing without microseconds
                ts = datetime.datetime.strptime(created, "%Y-%m-%dT%H:%M:%SZ") \
                          .replace(tzinfo=datetime.timezone.utc)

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

        log.info(f"Fetched {len(models)} total, {len(new_models)} > 2024-10-19")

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
        _upsert_batch(batch, run_id)


# ────────── Run as script ──────────
# if __name__ == "__main__":
#     rid = uuid.uuid4()
#     log.info(f"Starting HF fetch run {rid}")
#     get_models_tasks(rid)
#     log.info("Done.")