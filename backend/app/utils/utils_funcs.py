import datetime
import logging
import string
import uuid
import requests
import re

from sqlmodel import select
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from tenacity import retry, stop_after_attempt, wait_exponential

import nltk
from nltk.corpus import wordnet
from nltk.corpus import wordnet as wn
from nltk.stem import WordNetLemmatizer

from huggingface_hub import HfApi

from app.db import db
from app.models.mdl_staging_models import HFModelRaw
from app.config import Settings, get_settings

log = logging.getLogger("uvicorn")

settings: Settings = get_settings()

nltk.download("punkt")
nltk.download("wordnet")
nltk.download("averaged_perceptron_tagger_eng")
wn.ensure_loaded()

PLACEHOLDERS = {"_no_readme_", "_no_se_tasks_", "_no_abstract_"}
SESSION = requests.Session()
HEADERS = {
    "Authorization": f"Bearer {settings.hf_access_token}",
    "User-Agent": "python-requests/get_mdls_tasks_db",
}

# Initialize lemmatizer and punctuation set
wnl = WordNetLemmatizer()
punct = set(string.punctuation)

# 1) Define activities and their task‐lists as before
se_activities = [
    "Requirements engineering",
    "Software design",
    "Software implementation",
    "Software quality assurance",
    "Software maintenance",
]

se_tasks = [
    [
        "Anaphoric ambiguity treatment",
        "Requirements classification",
        "Requirement analysis and evaluation",
        "Specification generation",
        "Coreference detection",
        "Requirements elicitation",
        "Specification formalization",
        "Traceability automation",
        "Use cases generation",
        # SWBOOK:
        "Requirements engineering",
        "Requirements elicitation",
        "Requirements analysis",
        "Requirements specification",
        "Requirements validation",
        "Requirements review",
        "Requirements management",
        "Requirements scrubbing",
        "Requirements change control",
        "Software project requirement",
        "Software product requirement",
        "Functional requirement",
        "Nonfunctional requirement",
        "Technology constraints",
        "Quality of service constraints",
        "System requirement",
        "Software requirement",
    ],
    [
        "GUI retrieval",
        "Rapid prototyping",
        "Software specification synthesis",
        "System design",
        # SWBOOK:
        "Software design",
        "High-level design",
        "Detailed design",
        "Model-based design",
        "Structural design",
        "Behavioural design",
        "Design pattern",
        "Design rationale",
        "Software architecture",
        "Architectural design",
        "Architecture style",
        "Architecture pattern",
        "Architecture framework",
        "Architectural decisions",
    ],
    [
        "Code generation",
        "Code completion",
        "Code summarization",
        "Code search",
        "Code translation",
        "Code understanding",
        "API inference",
        "Program synthesis",
        "API recommendation",
        "Code editing",
        "Code representation",
        "Code comment generation",
        "Method name generation",
        "Code recommendation",
        "API documentation augment",
        "API documentation smells",
        "API entity and relation extraction",
        "Data analysis",
        "Fuzz driver generation",
        "Control flow graph generation",
        "Identifier normalization",
        "Instruction generation",
        "Type inference",
        # SWBOOK:
        "Software implementation",
        "Coding",
        "Reuse in construction",
        "Construction quality",
        "Construction Integration",
    ],
    [
        "Vulnerability detection",
        "Test generation",
        "Bug localization",
        "Verification",
        "Testing automation",
        "Fault localization",
        "Defect detection",
        "GUI testing",
        "Static analysis",
        "Binary taint analysis",
        "Compiler fuzzing",
        "Decompilation",
        "Invariant prediction",
        "Malicious code localization",
        "Mobile app crash detection",
        "Resource leak detection",
        "Test prediction",
        # SWBOOK:
        "Software quality",
        "Quality assurance",
        "Quality management",
        "Software testing",
        "Equivalence partitioning",
        "Syntax testing",
        "State transition testing",
        "Scenario testing",
        "Evidence-based testing",
        "Control flow testing",
        "Data flow testing",
        "Error guessing",
        "Exploratory testing",
        "Software security",
        "Information security",
        "Cybersecurity",
        "Security requirements",
        "Security design",
        "Security patterns",
        "Construction for security",
        "Security testing",
        "Vulnerability management",
    ],
    [
        "Program repair",
        "Code clone detection",
        "Code review",
        "Debugging",
        "Bug reproduction",
        "Review/commit/code classification",
        "Duplicate bug report detection",
        "Logging",
        "Log parsing",
        "Sentiment analysis",
        "Code revision",
        "Vulnerability repair",
        "API misuses repair",
        "Bug prediction",
        "Bug triage",
        "Code coverage prediction",
        "Code review explained",
        "Code-Review defects repair",
        "Crash bug repair",
        "Dockerfile Repair",
        "Patch correctness prediction",
        "Patch detection",
        "Program merge conflicts repair",
        "Rename Refactoring",
        "Tag recommendation",
        "Technical debt payback",
        "Traceability recovery",
        "Web test repair",
        "Type error repair",
        # SWBOOK:
        "Software maintenance",
        "Corrective maintenance",
        "Preventive maintenance",
        "Adaptive maintenance",
        "Additive maintenance",
        "Perfective maintenance",
        "Emergency maintenance",
    ],
]

# Lemmatization cache for efficiency
lemma_cache = {}

lemmatized_se_tasks = [
    [  # Requirements engineering
        ["anaphoric", "ambiguity", "treatment"],
        ["requirement", "classification"],
        ["requirement", "analysis", "and", "evaluation"],
        ["specification", "generation"],
        ["coreference", "detection"],
        ["requirement", "elicitation"],
        ["specification", "formalization"],
        ["traceability", "automation"],
        ["use", "case", "generation"],
        ["requirement", "engineering"],
        ["requirement", "elicitation"],
        ["requirement", "analysis"],
        ["requirement", "specification"],
        ["requirement", "validation"],
        ["requirement", "review"],
        ["requirement", "management"],
        ["requirement", "scrub"],
        ["requirement", "change", "control"],
        ["software", "project", "requirement"],
        ["software", "product", "requirement"],
        ["functional", "requirement"],
        ["nonfunctional", "requirement"],
        ["technology", "constraint"],
        ["quality", "of", "service", "constraint"],
        ["system", "requirement"],
        ["software", "requirement"],
    ],
    [  # Software design
        ["gui", "retrieval"],
        ["rapid", "prototyping"],
        ["software", "specification", "synthesis"],
        ["system", "design"],
        ["software", "design"],
        ["high-level", "design"],
        ["detailed", "design"],
        ["model-based", "design"],
        ["structural", "design"],
        ["behavioural", "design"],
        ["design", "pattern"],
        ["design", "rationale"],
        ["software", "architecture"],
        ["architectural", "design"],
        ["architecture", "style"],
        ["architecture", "pattern"],
        ["architecture", "framework"],
        ["architectural", "decision"],
    ],
    [  # Software implementation
        ["code", "generation"],
        ["code", "completion"],
        ["code", "summarization"],
        ["code", "search"],
        ["code", "translation"],
        ["code", "understanding"],
        ["api", "inference"],
        ["program", "synthesis"],
        ["api", "recommendation"],
        ["code", "edit"],
        ["code", "representation"],
        ["code", "comment", "generation"],
        ["method", "name", "generation"],
        ["code", "recommendation"],
        ["api", "documentation", "augment"],
        ["api", "documentation", "smell"],
        ["api", "entity", "and", "relation", "extraction"],
        ["data", "analysis"],
        ["fuzz", "driver", "generation"],
        ["control", "flow", "graph", "generation"],
        ["identifier", "normalization"],
        ["instruction", "generation"],
        ["type", "inference"],
        ["software", "implementation"],
        ["cod"],
        ["reuse", "in", "construction"],
        ["construction", "quality"],
        ["construction", "integration"],
    ],
    [  # Software quality assurance
        ["vulnerability", "detection"],
        ["test", "generation"],
        ["bug", "localization"],
        ["verification"],
        ["test", "automation"],
        ["fault", "localization"],
        ["defect", "detection"],
        ["gui", "test"],
        ["static", "analysis"],
        ["binary", "taint", "analysis"],
        ["compiler", "fuzzing"],
        ["decompilation"],
        ["invariant", "prediction"],
        ["malicious", "code", "localization"],
        ["mobile", "app", "crash", "detection"],
        ["resource", "leak", "detection"],
        ["test", "predictionsoftware", "quality"],
        ["quality", "assurance"],
        ["quality", "management"],
        ["software", "test"],
        ["equivalence", "partitioning"],
        ["syntax", "test"],
        ["state", "transition", "test"],
        ["scenario", "test"],
        ["evidence-based", "testing"],
        ["control", "flow", "test"],
        ["data", "flow", "testing"],
        ["error", "guess"],
        ["exploratory", "test"],
        ["software", "security"],
        ["information", "security"],
        ["cybersecurity"],
        ["security", "requirement"],
        ["security", "design"],
        ["security", "pattern"],
        ["construction", "for", "security"],
        ["security", "test"],
        ["vulnerability", "management"],
    ],
    [  # Software maintenance
        ["program", "repair"],
        ["code", "clone", "detection"],
        ["code", "review"],
        ["debug"],
        ["bug", "reproduction"],
        ["review/commit/code", "classification"],
        ["duplicate", "bug", "report", "detection"],
        ["log"],
        ["log", "parse"],
        ["sentiment", "analysis"],
        ["code", "revision"],
        ["vulnerability", "repair"],
        ["api", "misuse", "repair"],
        ["bug", "prediction"],
        ["bug", "triage"],
        ["code", "coverage", "prediction"],
        ["code", "review", "explain"],
        ["code-review", "defect", "repair"],
        ["crash", "bug", "repair"],
        ["crash", "bug", "repair"],
        ["dockerfile", "repair"],
        ["patch", "correctness", "prediction"],
        ["patch", "detection"],
        ["program", "merge", "conflict", "repair"],
        ["rename", "refactoring"],
        ["tag", "recommendation"],
        ["technical", "debt", "payback"],
        ["traceability", "recovery"],
        ["web", "test", "repair"],
        ["type", "error", "repair"],
        ["software", "maintenance"],
        ["corrective", "maintenance"],
        ["preventive", "maintenance"],
        ["adaptive", "maintenance"],
        ["additive", "maintenance"],
        ["perfective", "maintenance"],
        ["emergency", "maintenance"],
    ],
]


def precompile_se_task_patterns(lemmatized_se_tasks):
    """
    Build regex patterns for each lemmatized SE task phrase.
    """
    patterns = []
    for tasks in lemmatized_se_tasks:
        for task in tasks:
            phrase = " ".join(task)
            regex = re.compile(rf"\b{re.escape(phrase)}\b", flags=re.IGNORECASE)
            patterns.append((phrase, regex))
    return patterns


se_task_patterns = precompile_se_task_patterns(lemmatized_se_tasks)


def tokenize(text: str) -> list[str]:
    tokens = nltk.word_tokenize(text, preserve_line=True)
    return [w.lower() for w in tokens if not all(c in string.punctuation for c in w)]


def lemmatize(pair) -> str:
    word, tag = pair
    pos = {
        "N": wordnet.NOUN,
        "V": wordnet.VERB,
        "J": wordnet.ADJ,
        "R": wordnet.ADV,
    }.get(tag[0].upper(), wordnet.NOUN)

    if word in lemma_cache:
        return lemma_cache[word]

    lemma = wnl.lemmatize(word, pos)
    lemma_cache[word] = lemma
    return lemma


def lemmatize_sentence(words) -> list[str]:
    return [lemmatize(p) for p in nltk.pos_tag(words)]


async def _upsert_batch(pairs: list[tuple[str, str]], run_id: uuid.UUID):
    """
    Upsert a batch of (model_id, se_task) into hf_models_raw.
    """
    now = datetime.datetime.now()

    for model_id, se_task in pairs:
        if se_task in PLACEHOLDERS:
            continue
        stmt = select(HFModelRaw).where(
            HFModelRaw.model_id == model_id,
            HFModelRaw.run_id == run_id,
        )
        response = await db.session.execute(stmt)
        existing_row = response.scalar_one_or_none()
        if existing_row:
            old_tasks = existing_row.se_task or ""
            # Split on comma, normalize whitespace
            existing_list = [t.strip() for t in old_tasks.split(",") if t.strip()]
            new_tasks = [t.strip() for t in se_task.split(",") if t.strip()]
            updated_list = existing_list.copy()
            for t in new_tasks:
                if t not in updated_list:
                    updated_list.append(t)
            if updated_list != existing_list:
                existing_row.se_task = ", ".join(updated_list)
                try:
                    await db.session.commit()
                    log.info(
                        f"Updated hf_models_raw: {model_id} → se_task = {existing_row.se_task!r}"
                    )
                except SQLAlchemyError as e:
                    await db.session.rollback()
                    log.error(f"Failed to update se_task for {model_id}: {e}")
            else:
                log.debug(f"No new task to add for {model_id}, skipping update.")
            continue
        db.session.add(
            HFModelRaw(
                model_id=model_id,
                se_task=se_task,
                fetched_at=now,
                run_id=run_id,
            )
        )
    try:
        await db.session.commit()
    except IntegrityError:
        await db.session.rollback()


@retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=1, max=10))
def fetch_page(url: str) -> requests.Response:
    """
    Fetch a single page of Hugging Face models, with retry on failure.
    """
    resp = SESSION.get(url, headers=HEADERS)
    resp.raise_for_status()
    return resp


def extract_arxiv_id(tag_list):
    """
    Extracts the arXiv ID from a list of tags.

    Args:
        tag_list (list): List of strings representing model tags.

    Returns:
        str or None: The extracted arXiv ID if found, else None.
    """
    for tag in tag_list:
        match = re.search(r"arxiv:(\d+\.\d+)", tag)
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
        model_info = api.model_info(model_name, token=api_token)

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

    if arxiv is None:
        return None

    if arxiv == -1:
        return -1

    # Force arxiv into a list if it's a single string
    if isinstance(arxiv, str):
        arxiv = [arxiv]

    summary = None
    for arxiv_id in arxiv:
        # Arxiv ID is in the tags of the model
        url = f"https://huggingface.co/api/papers/{arxiv_id}"

        # Convert string to dict
        response = SESSION.get(
            url, allow_redirects=False, headers=HEADERS, timeout=(3, 10)
        )
        data = response.json()
        summary = data.get("summary")
        if not summary:
            print(f"No abstract found for {id} with arXiv ID {arxiv_id}")
            return "_no_abstract_"

    return summary