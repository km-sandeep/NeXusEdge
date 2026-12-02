from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TelemetryCreate(BaseModel):
    cpu_percent: float = Field(ge=0, le=100)
    memory_percent: float = Field(ge=0, le=100)
    memory_used_mb: float = Field(ge=0)
    disk_percent: float = Field(ge=0, le=100)
    uptime_seconds: float = Field(ge=0)
    temperature_c: float | None = None


class TelemetryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_id: int
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    disk_percent: float
    uptime_seconds: float
    temperature_c: float | None
    timestamp: datetime
