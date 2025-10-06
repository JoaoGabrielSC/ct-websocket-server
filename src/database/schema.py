from typing import Optional

from pydantic import BaseModel, ConfigDict


class ObjectVariablesBase(BaseModel):
    position_x: float
    position_y: float
    position_z: float
    width: float
    height: float
    length: float
    pitch: float
    row: float
    yaw: float


class ObjectVariablesCreate(ObjectVariablesBase):
    pass


class ObjectVariablesUpdate(ObjectVariablesBase):
    pass


class ObjectVariables(ObjectVariablesBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# Room schemas
class RoomBase(BaseModel):
    room_name: str


class RoomCreate(RoomBase):
    pass


class Room(RoomBase):
    room_id: int
    model_config = ConfigDict(from_attributes=True)


# CTScan schemas
class CTScanBase(BaseModel):
    patient_id: str


class CTScanCreate(CTScanBase):
    dicom_blob: bytes


class CTScan(CTScanBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
