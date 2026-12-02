from datetime import datetime, timezone, timedelta

from sqlalchemy.orm import Session
from sqlalchemy import update

from app.models.device import Device


HEARTBEAT_TIMEOUT_SECONDS = 45


def refresh_stale_devices(db: Session):
    cutoff = datetime.now(timezone.utc) - timedelta(
        seconds=HEARTBEAT_TIMEOUT_SECONDS
    )

    db.execute(
        update(Device)
        .where(
            Device.last_seen.isnot(None),
            Device.last_seen < cutoff,
            Device.status != "offline",
        )
        .values(status="offline")
    )

    db.commit()


def create_device(db: Session, device):
    db_device = Device(
        name=device.name,
        device_type=device.device_type,
        location=device.location,
        ip_address=device.ip_address,
        status="offline",
    )

    db.add(db_device)
    db.commit()
    db.refresh(db_device)

    return db_device


def get_devices(db: Session):
    refresh_stale_devices(db)
    return db.query(Device).all()


def get_device(db: Session, device_id: int):
    refresh_stale_devices(db)

    return (
        db.query(Device)
        .filter(Device.id == device_id)
        .first()
    )


def heartbeat_device(db: Session, device_id: int):
    device = db.query(Device).filter(
        Device.id == device_id
    ).first()

    if not device:
        return None

    device.status = "online"
    device.last_seen = datetime.now(timezone.utc)

    db.commit()
    db.refresh(device)

    return device


def update_device(db: Session, device_id: int, updated_device):
    device = db.query(Device).filter(
        Device.id == device_id
    ).first()

    if not device:
        return None

    device.name = updated_device.name
    device.device_type = updated_device.device_type
    device.location = updated_device.location
    device.ip_address = updated_device.ip_address

    db.commit()
    db.refresh(device)

    return device


def delete_device(db: Session, device_id: int):
    device = db.query(Device).filter(
        Device.id == device_id
    ).first()

    if not device:
        return None

    db.delete(device)
    db.commit()

    return device
