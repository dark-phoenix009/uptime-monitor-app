import asyncio
import logging

from app import database
from app.config import POLL_INTERVAL_SECONDS
from app.services.health_check import check_target

logger = logging.getLogger(__name__)


async def run_health_worker() -> None:
    logger.info("Health check worker started (interval=%ss)", POLL_INTERVAL_SECONDS)
    while True:
        try:
            targets = await asyncio.to_thread(database.list_target_urls)
            if targets:
                logger.info("Running health checks for %s target(s)", len(targets))
                for target in targets:
                    try:
                        await check_target(target["id"], target["url"])
                    except Exception:
                        logger.exception(
                            "Unexpected error checking target id=%s url=%s",
                            target["id"],
                            target["url"],
                        )
            else:
                logger.debug("No targets registered; skipping health check cycle")
        except Exception:
            logger.exception("Unexpected error in health check worker cycle")

        await asyncio.sleep(POLL_INTERVAL_SECONDS)
