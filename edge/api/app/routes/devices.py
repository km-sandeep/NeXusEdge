from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.device import DeviceCreate, DeviceResponse
from app.schemas.telemetry import TelemetryCreate, TelemetryResponse

from app.services.device_service import (
    create_device,
    get_devices,
    get_device,
    update_device,
    delete_device,
    heartbeat_device,
)

from app.services.telemetry_service import (
    create_telemetry,
    get_device_telemetry,
)

router = APIRouter(prefix="/devices", tags=["Devices"])


@router.post("/", response_model=DeviceResponse)
def register_device(device: DeviceCreate, db: Session = Depends(get_db)):
    return create_device(db, device)


@router.get("/", response_model=list[DeviceResponse])
def list_devices(db: Session = Depends(get_db)):
    return get_devices(db)


@router.post("/{device_id}/heartbeat", response_model=DeviceResponse)
def receive_heartbeat(device_id: int, db: Session = Depends(get_db)):
    device = heartbeat_device(db, device_id)

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    return device


@router.post("/{device_id}/telemetry", response_model=TelemetryResponse)
def receive_telemetry(
    device_id: int,
    data: TelemetryCreate,
    db: Session = Depends(get_db),
):
    record = create_telemetry(db, device_id, data)

    if not record:
        raise HTTPException(status_code=404, detail="Device not found")

    return record


@router.get("/{device_id}/telemetry", response_model=list[TelemetryResponse])
def read_telemetry(
    device_id: int,
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    records = get_device_telemetry(db, device_id, limit)

    if records is None:
        raise HTTPException(status_code=404, detail="Device not found")

    return records


@router.get("/{device_id}", response_model=DeviceResponse)
def get_single_device(device_id: int, db: Session = Depends(get_db)):
    device = get_device(db, device_id)

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    return device


@router.put("/{device_id}", response_model=DeviceResponse)
def update_single_device(
    device_id: int,
    device: DeviceCreate,
    db: Session = Depends(get_db),
):
    updated = update_device(db, device_id, device)

    if not updated:
        raise HTTPException(status_code=404, detail="Device not found")

    return updated


@router.delete("/{device_id}")
def delete_single_device(device_id: int, db: Session = Depends(get_db)):
    deleted = delete_device(db, device_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Device not found")

    return {"message": "Device deleted successfully"}
