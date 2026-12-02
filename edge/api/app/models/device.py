from sqlalchemy import Column, Integer, String, DateTime
from app.database.database import Base


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    device_type = Column(String, nullable=False)
    location = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    status = Column(String, default="offline", nullable=False)
    last_seen = Column(DateTime(timezone=True), nullable=True)
