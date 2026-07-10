import asyncio
import logging
import time

import httpx

from app import database
from app.config import HTTP_TIMEOUT_SECONDS

logger = logging.getLogger(__name__)


def is_up_status(status_code: int) -> bool:
    return 200 <= status_code < 400


async def probe_url(url: str) -> tuple[int, int, bool]:
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(
            timeout=HTTP_TIMEOUT_SECONDS,
            follow_redirects=True,
        ) as client:
            response = await client.get(url)
            latency_ms = int((time.perf_counter() - start) * 1000)
            status_code = response.status_code
            return status_code, latency_ms, is_up_status(status_code)
    except httpx.TimeoutException:
        latency_ms = int((time.perf_counter() - start) * 1000)
        logger.error("Health check timed out for %s after %ss", url, HTTP_TIMEOUT_SECONDS)
        return 0, latency_ms, False
    except httpx.HTTPError as exc:
        latency_ms = int((time.perf_counter() - start) * 1000)
        logger.error("Health check failed for %s: %s", url, exc)
        return 0, latency_ms, False


async def check_target(target_id: int, url: str) -> None:
    status_code, latency_ms, is_up = await probe_url(url)

    def _save_metric() -> None:
        database.insert_metric(target_id, status_code, latency_ms, is_up)

    await asyncio.to_thread(_save_metric)
    logger.info(
        "Recorded metric for %s: status=%s latency_ms=%s is_up=%s",
        url,
        status_code,
        latency_ms,
        is_up,
    )
