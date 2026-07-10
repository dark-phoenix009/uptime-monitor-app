import asyncio
import logging
import sqlite3

from fastapi import HTTPException

from app import database

logger = logging.getLogger(__name__)


async def create_target(url: str) -> dict:
    def _insert() -> dict:
        return database.insert_target(url)

    try:
        return await asyncio.to_thread(_insert)
    except sqlite3.IntegrityError as exc:
        logger.warning("Duplicate target URL rejected: %s", url)
        raise HTTPException(status_code=409, detail="Target URL already exists") from exc


async def get_targets_with_metrics() -> list[dict]:
    return await asyncio.to_thread(database.list_targets_with_latest_metric)
