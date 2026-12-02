
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DeviceCreate(BaseModel):
    name: str
    device_type: str
    location: str
    ip_address: str


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    device_type: str
    location: str | None = None
    ip_address: str | None = None
    status: str
    last_seen: datetime | None = None

