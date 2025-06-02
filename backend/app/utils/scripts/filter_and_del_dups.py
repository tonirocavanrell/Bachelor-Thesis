import os
import csv
import logging
import asyncio
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import uuid

import pandas as pd
from sqlmodel import delete, select
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from dotenv import load_dotenv
from app.db import db

# your imports—adjust paths as needed
from app.models.mdl_staging_models import HFModelRaw
from app.utils.scripts.get_mdls_tasks_readme import get_readme

load_dotenv()
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

def process_model(model_id):
    return get_readme(model_id)


def detect_similar_cards(model_ids, model_cards, threshold=0.99):
    """
    Given parallel lists of model_ids and their card text, use TF-IDF + cosine
    similarity to find near-duplicate cards.
    Return a set of duplicated model_ids.
    """
    log.info("Detecting similar Cards (n=%d)", len(model_cards))

    # TF-IDF encode (skip empty strings)
    vectorizer = TfidfVectorizer(stop_words="english", max_features=10_000)
    tfidf = vectorizer.fit_transform(model_cards)

    # Cosine similarity, upper triangle
    sim_mat = cosine_similarity(tfidf, dense_output=False).tocoo()
    rows, cols, vals = sim_mat.row, sim_mat.col, sim_mat.data
    mask = rows < cols
    rows, cols, vals = rows[mask], cols[mask], vals[mask]

    duplicates = set()
    for r, c, score in zip(rows, cols, vals):
        if score >= threshold:
            log.info("Model[%d] and Model[%d] are duplicates (score=%.3f)", r, c, score)
            duplicates.add(c)

    log.info("Number of duplicates about to be deleted: %d", len(duplicates))
    return { model_ids[i] for i in duplicates }


async def delete_duplicated_models(duplicated_models):
    if not duplicated_models:
        log.info("No duplicates to delete.")
        return

    query = delete(HFModelRaw).where(HFModelRaw.model_id.in_(duplicated_models))
    try:
        res = await db.session.execute(query)
        await db.session.commit()
        log.info("Deleted %d rows", res.rowcount)
    except Exception:
        log.exception("Failed to delete duplicated models")


async def filter_dups(run_id: uuid.UUID):
    # Step 1: load & group from DB
    q = select(HFModelRaw.model_id, HFModelRaw.se_task).where(HFModelRaw.run_id == run_id)
    result = await db.session.execute(q)
    rows = result.all()

    df = pd.DataFrame(rows, columns=["Model ID", "SE Tasks Found"])
    grouped = (
        df.groupby("Model ID")["SE Tasks Found"]
          .agg(lambda s: ", ".join(sorted(set(s))))
          .reset_index()
    )
    model_ids = grouped["Model ID"].tolist()
    log.info("%d unique models after filtering placeholders", len(model_ids))

    # Step 2: fetch all cards in parallel
    model_cards = []
    with ThreadPoolExecutor() as exe:
        for model_id, readme_content, status in exe.map(process_model, model_ids):
            model_cards.append(readme_content or "")
            log.info("Fetched %s: %s", model_id, 'OK' if readme_content else status)

    # Step 3: detect duplicates
    duplicated_models = set()
    try:
        duplicated_models = detect_similar_cards(model_ids, model_cards)
    except Exception:
        log.exception("Error during duplicate detection")

    # Step 4: delete duplicated models
    await delete_duplicated_models(duplicated_models)

    log.info("filter_dups(run_id=%s) completed", run_id)
