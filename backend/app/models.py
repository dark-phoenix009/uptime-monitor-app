from pydantic import BaseModel, HttpUrl


class TargetCreate(BaseModel):
    url: HttpUrl


class MetricResponse(BaseModel):
    status_code: int
    latency_ms: int
    is_up: bool
    timestamp: str


class TargetResponse(BaseModel):
    id: int
    url: str
    created_at: str
    latest_metric: MetricResponse | None = None


class TargetCreateResponse(BaseModel):
    id: int
    url: str
    created_at: str
