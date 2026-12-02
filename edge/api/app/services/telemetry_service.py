from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.device import Device
from app.models.telemetry import Telemetry


def create_telemetry(db: Session, device_id: int, data):
    device = db.query(Device).filter(Device.id == device_id).first()

    if not device:
        return None

    record = Telemetry(
        device_id=device_id,
        cpu_percent=data.cpu_percent,
        memory_percent=data.memory_percent,
        memory_used_mb=data.memory_used_mb,
        disk_percent=data.disk_percent,
        uptime_seconds=data.uptime_seconds,
        temperature_c=data.temperature_c,
    )

    device.status = "online"
    device.last_seen = datetime.now(timezone.utc)

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


def get_device_telemetry(db: Session, device_id: int, limit: int = 100):
    device = db.query(Device).filter(Device.id == device_id).first()

    if not device:
        return None

    return (
        db.query(Telemetry)
        .filter(Telemetry.device_id == device_id)
        .order_by(Telemetry.timestamp.desc())
        .limit(limit)
        .all()
    )
