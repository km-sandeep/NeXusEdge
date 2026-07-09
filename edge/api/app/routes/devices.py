from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.device import DeviceCreate, DeviceResponse

from app.services.device_service import (
    create_device,
    get_devices,
    get_device,
    update_device,
    delete_device,
)

router = APIRouter(
    prefix="/devices",
    tags=["Devices"],
)


@router.post("/", response_model=DeviceResponse)
def register_device(
    device: DeviceCreate,
    db: Session = Depends(get_db),
):
    return create_device(db, device)


@router.get("/", response_model=list[DeviceResponse])
def list_devices(
    db: Session = Depends(get_db),
):
    return get_devices(db)


@router.get("/{device_id}", response_model=DeviceResponse)
def get_single_device(
    device_id: int,
    db: Session = Depends(get_db),
):

    device = get_device(db, device_id)

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    return device


@router.put("/{device_id}", response_model=DeviceResponse)
def update_single_device(
    device_id: int,
    device: DeviceCreate,
    db: Session = Depends(get_db),
):

    updated = update_device(
        db,
        device_id,
        device,
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    return updated


@router.delete("/{device_id}")
def delete_single_device(
    device_id: int,
    db: Session = Depends(get_db),
):

    deleted = delete_device(
        db,
        device_id,
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    return {
        "message": "Device deleted successfully"
    }
