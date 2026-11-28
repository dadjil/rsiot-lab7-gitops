from pydantic import BaseModel, Field

class ReadingIn(BaseModel):
    device_id: str = Field(..., min_length=1)
    value: float

class Reading(ReadingIn):
    id: str
    ts: float

class Alert(BaseModel):
    id: str
    reading_id: str
    device_id: str
    value: float
    threshold: float
    ts: float
