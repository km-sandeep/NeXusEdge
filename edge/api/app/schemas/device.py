from pydantic import BaseModel


class DeviceCreate(BaseModel):
    name: str
    device_type: str
    location: str
    ip_address: str


class DeviceResponse(DeviceCreate):
    id: int
    status: str

    class Config:
        from_attributes = True

