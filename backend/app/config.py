import os
from pathlib import Path

DB_PATH = Path(os.getenv("DB_PATH", "/app/data/monitor.db"))
POLL_INTERVAL_SECONDS = 60
HTTP_TIMEOUT_SECONDS = 5.0
