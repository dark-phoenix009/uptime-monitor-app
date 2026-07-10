import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import database
from app.models import TargetCreate, TargetCreateResponse, TargetResponse
from app.services import targets
from app.worker import run_health_worker

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await asyncio.to_thread(database.init_db)
    logger.info("Database initialized")
    worker_task = asyncio.create_task(run_health_worker())
    yield
    worker_task.cancel()
    try:
        await worker_task
    except asyncio.CancelledError:
        logger.info("Health check worker stopped")


app = FastAPI(title="Uptime Monitor API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/targets", response_model=TargetCreateResponse, status_code=201)
async def create_target(payload: TargetCreate) -> TargetCreateResponse:
    target = await targets.create_target(str(payload.url))
    return TargetCreateResponse(**target)


@app.get("/api/targets", response_model=list[TargetResponse])
async def list_targets() -> list[TargetResponse]:
    records = await targets.get_targets_with_metrics()
    return [TargetResponse(**record) for record in records]
