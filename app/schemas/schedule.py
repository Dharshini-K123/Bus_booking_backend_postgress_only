from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Literal, Optional, List
from datetime import date, time, datetime, timedelta, timezone
import re

import pytz
from sqlalchemy import String

VALID_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# ===================== DRIVER =====================
class DriverBase(BaseModel):
    driver_name: str = Field(..., min_length=3, max_length=50)
    age: int = Field(..., ge=21, le=65)
    gender: Literal["Male", "Female", "Other"]
    contact_number: str = Field(..., pattern=r"^[6-9]\d{9}$")

    @field_validator("contact_number")
    def validate_contact(cls, value):
        if not re.match(r"^[6-9]\d{9}$", value):
            raise ValueError("Invalid contact number")
        return value


class DriverCreate(DriverBase):
    license: bytes


class DriverRead(DriverBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True


# ===================== CAPTAIN =====================
class CaptainBase(BaseModel):
    captain_name: str
    age: int
    gender: Literal["Male", "Female", "Other"]
    contact_number: str


class CaptainCreate(CaptainBase):
    pass


class CaptainRead(CaptainBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True


# ===================== AVAILABILITIES =====================
class DriverAvailabilityBase(BaseModel):
    driver_id: int
    availability_date: date
    available_location:str
    status: Optional[str]

    @field_validator("availability_date")
    def check_date_future(cls, v):
        if v < date.today():
            raise ValueError("Availability date cannot be in the past")
        return v


class DriverAvailabilityCreate(DriverAvailabilityBase):
    pass


class DriverAvailabilityRead(DriverAvailabilityBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True


class CaptainAvailabilityBase(BaseModel):
    captain_id: int
    availability_date: date
    available_location:str
    status: Optional[str]

    @field_validator("availability_date")
    def check_date_future(cls, v):
        if v != date.today():
            raise ValueError("Availability date cannot be in the past")
        return v


class CaptainAvailabilityCreate(CaptainAvailabilityBase):
    pass


class CaptainAvailabilityRead(CaptainAvailabilityBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True

def get_current_ist_time() -> str:
    """Return current Indian Standard Time in HH:MM:SS format (24-hour)."""
    ist = pytz.timezone("Asia/Kolkata")
    now_ist = datetime.now(ist)
    return now_ist.strftime("%H:%M:%S")

VALID_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

class ScheduleBase(BaseModel):
    bus_id: int
    route_id: int
    schedule_date: Optional[date]=None
    start_date: Optional[date]=None
    end_date: Optional[date]=None
    frequency_days: Optional[List[str]]=None
    departure_time: time = Field(
    default_factory=lambda: datetime.now(pytz.timezone("Asia/Kolkata")).time().replace(microsecond=0),
    description="Departure time (IST)"
)
    driver_id: Optional[int]=None
    captain_id: Optional[int]=None
    avg_speed_kmph: float = 40.0
    is_override: bool = False


class ScheduleCreate(ScheduleBase):
    @model_validator(mode="after")
    def check_date_or_frequency(self):
        date_val = self.schedule_date
        start = self.start_date
        end = self.end_date
        freq = self.frequency_days


        if date_val:
            if start or end or (freq and len(freq) > 0):
                raise ValueError("Provide either 'date' OR 'start_date/end_date + frequency_days', not both")
            if date_val <= date.today():
                raise ValueError("Date must be a future date")
        else:
            if not (start and end and freq and len(freq) > 0):
                raise ValueError("Either 'date' OR ('start_date', 'end_date', 'frequency_days') must be provided")
            if start <= date.today():
                raise ValueError("Start date must be a future date")
            if end < start:
                raise ValueError("End date cannot be before start date")
            invalid_days = [d for d in freq if d not in VALID_DAYS]
            if invalid_days:
                raise ValueError(f"Invalid frequency days: {invalid_days}")

        return self
class ScheduleUpdate(ScheduleBase):
    pass

class ScheduleRead(ScheduleBase):
    id: int
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    model_config = {
        "from_attributes": True
    }