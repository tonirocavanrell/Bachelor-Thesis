import datetime
import json
import logging
import os
import uuid
import re

from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
from huggingface_hub import HfApi

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from sqlmodel import select
from app.db import db
from app.models.mdl_staging_models import HFModelRaw
from app.utils.scripts.get_mdls_tasks_readme import _upsert_batch, fetch_page, se_task_patterns, tokenize, lemmatize_sentence, HEADERS, SESSION
from app.config import Settings, get_settings

settings: Settings = get_settings()

log = logging.getLogger('uvicorn')

def extract_se_tasks_from_abstract(abstract: str) -> list[str]:
    """
    Lowercase-regex scan against your precompiled se_task_patterns.
    """
    if not isinstance(abstract, str) or not abstract.strip():
        return ["_no_abstract_"]
    tokens = tokenize(abstract)
    lemmas = lemmatize_sentence(tokens)
    text = " ".join(lemmas)
    found = [phrase for phrase, pat in se_task_patterns if pat.search(text)]
    if found:
        log.info(f"Found SE tasks in abstract: {found}")
    return found or ["_no_se_tasks_"]


def extract_arxiv_id(tag_list):
    """
    Extracts the arXiv ID from a list of tags.

    Args:
        tag_list (list): List of strings representing model tags.

    Returns:
        str or None: The extracted arXiv ID if found, else None.
    """

    for tag in tag_list:
        match = re.search(r'arxiv:(\d+\.\d+)', tag)
        if match:
            return match.group(1)  # Extract the ID
    return None  # Return None if no arXiv ID is found


def get_arxiv_id(model_name):
    """
    Retrieves the arXiv ID from a Hugging Face model's metadata.

    Args:
        model_name (str): The model identifier on Hugging Face.

    Returns:
        str or int: The arXiv ID string, -1 if not found, or None if an error occurs.
    """

    try:
        api_token = settings.hf_access_token

        # Initialize the Hugging Face API
        api = HfApi(token=api_token)
        
        # Fetch model information
        model_info = api.model_info(model_name,token=api_token)

        # Extract arXiv ID from tags
        tags = model_info.tags
        
        if tags is None:
            print(f"No tags found for {model_name}.")
            return None
        
        arxiv_id = extract_arxiv_id(tags)

        if not arxiv_id:
            print(f"No arXiv ID found for {model_name}.")
            return -1

        print(f"ArXiv ID for {model_name}: {arxiv_id}")
        return arxiv_id
    except Exception as e:
        print(f"Error retrieving model metadata: {e}")
        return None

api = HfApi(token=settings.hf_access_token)

def get_abstract(id):
    """
    Retrieves the abstract text from the Hugging Face Papers section using the arXiv ID.

    Args:
        id (str): The model ID.

    Returns:
        str or int: The abstract text, -1 if no arXiv ID was found, or None if retrieval failed.
    """

    arxiv = get_arxiv_id(id)
    print(f"arxiv for {id}: {arxiv}")

    if arxiv == None: 
        return None

    if arxiv == -1:
        return -1
    
    # Force arxiv into a list if it's a single string
    if isinstance(arxiv, str):
        arxiv = [arxiv]
    
    abstract = ''
    for arxiv_id in arxiv:
        # Arxiv ID is in the tags of the model
        url = f"https://huggingface.co/api/papers/{arxiv_id}"

        # Convert string to dict
        response = SESSION.get(url, allow_redirects=False, headers=HEADERS) 
        data = response.json()
        summary = data.get("summary")
        if not summary:
            print(f"No abstract found for {id} with arXiv ID {arxiv_id}")
            return "_no_abstract_"
        
    return summary

def process_model_abstract(model_meta: dict) -> list[tuple[str,str]]:
    """
    Given a single HF model metadata dict, fetch its arXiv abstract,
    match SE tasks, and return a list of (model_id, se_task).
    """
    mid = model_meta["modelId"]
    abstract = get_abstract(mid)
    if not abstract:
        return [(mid, "_no_abstract_")]

    tasks = extract_se_tasks_from_abstract(abstract)
    # you can choose to join multiple tasks into one string:
    print(f"For model {mid} found tasks: {tasks}")
    joined = ", ".join(tasks)
    return [(mid, joined)]


@retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=1, max=10))
async def get_models_abstract_tasks(run_id: uuid.UUID):
    """
    ETL pipeline for arXiv‐abstract based SE‐task matching:
    1) Page through HF models (optionally cut off older than `cutoff`)
    2) In parallel, process each model to extract tasks from abstracts
    3) Upsert into hf_models_raw with run_id, skipping duplicates
    """
    next_url = next_url = "https://huggingface.co/api/models?sort=createdAt&direction=-1"
    cutoff = datetime.datetime(2024, 10, 19, tzinfo=datetime.timezone.utc)
    batch: list[tuple[str,str]] = []

    # optional: only process models newer than cutoff
    if cutoff is None:
        # default to yesterday UTC
        cutoff = datetime.datetime.now() - datetime.timedelta(days=1)

    while next_url:
        resp = fetch_page(next_url)
        models = resp.json()

        # stop‐early + filtering by createdAt, if present
        new_models = []
        for m in models:
            created = m.get("createdAt")
            if created:
                # parse ISO
                try:
                    ts = datetime.datetime.fromisoformat(created.rstrip("Z"))
                    ts = ts.replace(tzinfo=datetime.timezone.utc)
                except ValueError:
                    ts = datetime.datetime.strptime(created, "%Y-%m-%dT%H:%M:%S.%fZ")
                if ts < cutoff:
                    break
            new_models.append(m)

        if not new_models:
            break

        # advance pagination
        links = resp.headers.get("Link", "")
        next_url = None
        for part in links.split(","):
            if 'rel="next"' in part:
                next_url = part.split(";")[0].strip("<>")
                break

        log.info(f"Abstract-ETL: fetched {len(models)} models, {len(new_models)} ≥ cutoff")

        # parallel extract + batch
        with ThreadPoolExecutor() as exe:
            futures = [exe.submit(process_model_abstract, m) for m in new_models]
            for f in as_completed(futures):
                batch.extend(f.result())
                if len(batch) >= 500:
                    await _upsert_batch(batch, run_id)
                    batch.clear()

    # flush the tail
    if batch:
        await _upsert_batch(batch, run_id)
