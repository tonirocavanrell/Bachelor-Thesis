import os
import datetime
import logging
import re
import google.generativeai as genai
from typing import Optional
from sqlmodel import select
from sqlalchemy.exc import SQLAlchemyError

from app.db import db
from app.models.mdl_staging_models import HFModelStaging

from app.utils.utils_funcs import get_abstract
from app.utils.scripts.get_mdls_tasks_readme import get_readme
from app.config import Settings, get_settings

settings: Settings = get_settings()

log = logging.getLogger("uvicorn")

# Initialize Gemini once (adjust model_name or credentials as needed)
genai.configure(api_key=settings.gemini_api_token)  # or however you configure
gemini = genai.GenerativeModel(model_name="models/gemini-2.0-flash")

async def get_reasoning(
    model_id: str,
    prompt_path: str
):
    """
    1) Read the activity‐specific prompt from `prompt_path`.
    2) Fetch README + abstract for `model_id`.
    3) Build a single prompt, call Gemini, and parse “Decision” vs “Reasoning.”
    4) If Decision == “No”, return None. Otherwise return the reasoning string.
    """
    

    # 1) Load the static prompt
    if not os.path.isfile(prompt_path):
        log.error(f"Prompt file not found at: {prompt_path}")
        return None

    with open(prompt_path, "r") as f:
        base_prompt = f.read().strip()

    # 2) Fetch README and abstract
        # get_readme should return (model_id, readme_content, readme_status)
    _mid, readme_content, _readme_status = get_readme(model_id)
    abstract = get_abstract(model_id) or ""

    # 3) Build the full prompt string
    full_prompt = (
        f"{base_prompt}\n\n"
        f"Model ID: {model_id}\n\n"
        f"{readme_content}\n\n"
        f"Associated arXiv paper: {abstract}"
    )

    # 4) Call Gemini
    try:
        safety_settings = [
            {"category": "HARM_CATEGORY_DANGEROUS",       "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HARASSMENT",      "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH",     "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT","threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT","threshold": "BLOCK_NONE"},
        ]
        response = gemini.generate_content(full_prompt, safety_settings=safety_settings)
        text = response.text.strip()
        log.debug(f"  → Gemini raw response for {model_id}: “{text}”")
    except Exception as e:
        log.error(f"  → Error calling Gemini.generate_content for {model_id}: {e}")
        return None

    # 5) Parse “Decision; Reasoning”. Expect exactly one “;” separator.
    text = response.text.strip()
    for line in text.splitlines():
        m = re.match(r'^\s*(yes|no)\s*;\s*(.+)$', line, re.IGNORECASE)
        if m:
            decision = m.group(1).lower()        # “yes” or “no”
            reasoning = m.group(2).strip()       # everything after the semicolon
            break
    else:
        # fallback: couldn’t find “Yes;” or “No;”
        return None, None

    if decision == "no":
        return None, decision
    log.info(f"  → Gemini decided {decision} for {model_id}. Reasoning: {reasoning[:80]}…")
    return reasoning, decision