import logging
import datetime
from sqlmodel import delete, select
from starlette.concurrency import run_in_threadpool
from huggingface_hub import HfApi
from huggingface_hub.utils import HfHubHTTPError, RepositoryNotFoundError

from app.config import Settings, get_settings
from app.db import db
from app.models.sql_models import Repository, RepositoryTypeEnum

log = logging.getLogger("uvicorn")

settings: Settings = get_settings()

api_token = settings.hf_access_token

async def update_metrics_from_huggingface():
    """
    Update downloads, likes, and normalized created_at for all model repositories.
    If a repository no longer exists on Hugging Face (HTTP 404), delete it from the database.
    """
    api = HfApi(token=api_token)

    # Fetch all model repositories
    stmt = select(Repository).where(Repository.repository_type == RepositoryTypeEnum.model)
    result = await db.session.execute(stmt)
    repos = result.scalars().all()

    updated_count = 0
    deleted_count = 0

    for repo in repos:
        try:
            # Fetch repo info from Hugging Face (blocking call executed in thread pool)
            info = await run_in_threadpool(api.model_info, repo.external_id)
            log.info(f"Checking metrics for {repo.external_id}...")

            # Update metrics
            repo.downloads = info.downloads
            repo.likes = getattr(info, 'likes', getattr(info, 'starCount', None))

            # Extract created_at, falling back to cardData if needed
            raw_created = getattr(info, 'created_at', None)
            # HuggingFace API sometimes nests date in cardData.createdAt
            if raw_created is None and hasattr(info, 'cardData') and info.cardData:
                created_str = info.cardData.get('createdAt') or info.cardData.get('created_at')
                if created_str:
                    try:
                        from dateutil.parser import isoparse
                        raw_created = isoparse(created_str)
                    except Exception:
                        log.warning(f"Unable to parse createdAt for {repo.external_id}: {created_str}")
            if raw_created:
                # convert to UTC and drop tzinfo if present
                if getattr(raw_created, 'tzinfo', None) is not None:
                    raw_created = raw_created.astimezone(datetime.timezone.utc).replace(tzinfo=None)
                repo.created_at = raw_created

            updated_count += 1

        except RepositoryNotFoundError:
            # The repo truly doesn't exist; delete from database
            log.warning(f"Model {repo.external_id} not found; deleting from database.")
            await db.session.execute(
                delete(Repository).where(Repository.repository_id == repo.repository_id)
            )
            deleted_count += 1
            continue

        except HfHubHTTPError as e:
            # HTTP errors: extract status if available
            status = getattr(e, 'status_code', None) or (hasattr(e, 'response') and e.response.status_code)
            if status == 429:
                log.warning(f"Rate limit hit updating {repo.external_id} (HTTP 429); will retry later.")
                continue
            # Other HTTP errors do not imply deletion
            log.error(f"HTTP error updating {repo.external_id}: (status={status}) {e}")

        except Exception as e:
            log.error(f"Failed to update metrics for {repo.external_id}: {e}")

    # Commit all changes at once
    await db.session.commit()
    log.info(f"Metrics update complete: {updated_count} repositories updated, {deleted_count} deleted.")