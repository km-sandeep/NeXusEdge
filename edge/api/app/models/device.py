from sqlalchemy import Column, Integer, String
from app.database.database import Base


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)

    device_type = Column(String, nullable=False)

    location = Column(String)

    ip_address = Column(String)

    status = Column(String, default="offline")
