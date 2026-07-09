from sqlalchemy.orm import Session

from app.models.device import Device


def create_device(db: Session, device):

    db_device = Device(
        name=device.name,
        device_type=device.device_type,
        location=device.location,
        ip_address=device.ip_address,
    )

    db.add(db_device)
    db.commit()
    db.refresh(db_device)

    return db_device


def get_devices(db: Session):

    return db.query(Device).all()


def get_device(db: Session, device_id: int):

    return db.query(Device).filter(Device.id == device_id).first()


def update_device(db: Session, device_id: int, updated_device):

    device = get_device(db, device_id)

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

    device = get_device(db, device_id)

    if not device:
        return None

    db.delete(device)
    db.commit()

    return device
