from sqlalchemy import Column, Float, Integer, LargeBinary, String, Text

from .database import Base

DEFAULT: float = 0.0


class ObjectVariables(Base):
    __tablename__ = "object_variables"

    id = Column(Integer, primary_key=True, index=True)
    position_x = Column(Float, default=DEFAULT)
    position_y = Column(Float, default=DEFAULT)
    position_z = Column(Float, default=DEFAULT)
    width = Column(Float, default=1)
    height = Column(Float, default=1)
    length = Column(Float, default=1)
    pitch = Column(Float, default=DEFAULT)
    row = Column(Float, default=DEFAULT)
    yaw = Column(Float, default=DEFAULT)


class Room(Base):
    __tablename__ = "rooms"

    room_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    room_name = Column(String, nullable=False)


class CTScan(Base):
    __tablename__ = "ctscan"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    patient_id = Column(String, nullable=False)
    dicom_blob = Column(LargeBinary, nullable=False)
