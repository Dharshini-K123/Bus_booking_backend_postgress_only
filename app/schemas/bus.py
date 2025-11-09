from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, field_validator, Field, model_validator
import re


class BusTypeCreate(BaseModel):
    bus_type: str = Literal["seater","sleeper","mixed"]
    ac_type: str = Literal["ac","nonac"]
    max_seater_seats: Optional[int] = Field(None, ge=0,le=60,description="maximum seats are only 60")
    max_sleeper_seats: Optional[int] = Field(None, ge=0,le=60,description="maximum seats are only 60")

    @model_validator(mode='before')
    def normalize_zeros(cls, values):

        if isinstance(values, dict):
            for key in ["max_seater_seats", "max_sleeper_seats"]:
                if key in values and values[key] == 0:
                    values[key] = None
        return values
    
    @field_validator("bus_type")
    def validate_bus_type(cls, v):
        allowed_types = {"seater", "sleeper", "mixed"}
        if v.lower() not in allowed_types:
            raise ValueError(f"Bus type must be one of {allowed_types}")
        return v.lower()

    @field_validator("ac_type")
    def validate_ac_type(cls, v):
        allowed_ac_types = {"ac", "nonac"}
        if v.lower() not in allowed_ac_types:
            raise ValueError(f"AC type must be one of {allowed_ac_types}")
        return v.lower()

    @field_validator("max_seater_seats")
    def validate_seater_seats(cls, v, info):
        bus_type = info.data.get("bus_type")
        if bus_type == "seater" and (v is None or v <= 0):
            raise ValueError("max_seater_seats must be provided and positive for 'seater' bus type")
        if bus_type == "sleeper" and v is not None:
            raise ValueError("max_seater_seats should be null for 'sleeper' bus type")
        return v

    @field_validator("max_sleeper_seats")
    def validate_sleeper_seats(cls, v, info):
        bus_type = info.data.get("bus_type")
        if bus_type == "sleeper" and (v is None or v <= 0):
            raise ValueError("max_sleeper_seats must be provided and positive for 'sleeper' bus type")
        if bus_type == "seater" and v is not None:
            raise ValueError("max_sleeper_seats should be null for 'seater' bus type")
        return v

    @model_validator(mode='after')
    def validate_mixed_type(self):
        if self.bus_type == "mixed":
            if self.max_seater_seats is None or self.max_seater_seats <= 0:
                raise ValueError("max_seater_seats must be provided for 'mixed' bus type")
            if self.max_sleeper_seats is None or self.max_sleeper_seats <= 0:
                raise ValueError("max_sleeper_seats must be provided for 'mixed' bus type")
        return self

    model_config = {
        "from_attributes": True
    }

class BusTypeRead(BusTypeCreate):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None



class LayoutBase(BaseModel):
    left_column: int = Field(..., gt=0)
    right_column: int = Field(..., gt=0)
    layout_name: str = Field(..., max_length=50)
    left_lower_seat_type: str = Field(..., description="seater/sleeper")
    right_lower_seat_type: str = Field(..., description="seater/sleeper")
    left_upper_seat_type: Optional[str] = Field(None, description="seater/sleeper")
    right_upper_seat_type: Optional[str] = Field(None, description="seater/sleeper")


    @field_validator("left_upper_seat_type", "right_upper_seat_type", mode="before")
    def normalize_optional_strings(cls, v):
        if v in (None, "", "string", "null"):
            return None
        return v

  
    @field_validator("left_lower_seat_type", "right_lower_seat_type",
                     "left_upper_seat_type", "right_upper_seat_type")
    def validate_seat_types(cls, v):
        if v is not None:
            allowed = {"seater", "sleeper"}
            if v.lower() not in allowed:
                raise ValueError(f"Seat type must be one of {allowed}")
            return v.lower()
        return v

    model_config = {"from_attributes": True}

class LayoutCreate(LayoutBase):
        left_column:int=Field(...,ge=0,le=2,description="Left side columns (0–2)")
        right_column:int=Field(...,ge=0,le=3,description="Right side columns (0–3)")

class LayoutRead(LayoutBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class BusImageBase(BaseModel):
    image_data: str = Field(..., description="Base64 encoded image data")


class BusImageCreate(BusImageBase):
    bus_id:int=Field(...)


class BusImageResponse(BaseModel):
    id: int
    filename: str
    content_type: str
    message: str
    bus_id:int
    model_config = {
        "from_attributes": True  
    }



# ------------------ Bus Schemas ------------------ #
class BusBase(BaseModel):
    bus_name: str = Field(..., max_length=50)
    registration_number: str = Field(..., max_length=50)
    bus_type_id: int
    layout_id: int
    seater_rows: Optional[int] = Field(None, ge=0)
    sleeper_rows: Optional[int] = Field(None, ge=0)
    default_seater_price: Optional[float] = Field(None, ge=0)
    default_sleeper_price: Optional[float] = Field(None, ge=0)

    @model_validator(mode='before')
    def normalize_zeros(cls, values):
        if isinstance(values, dict):
            for key in ["seater_rows", "sleeper_rows","default_seater_price","default_sleeper_price"]:
                if key in values and values[key] == 0:
                    values[key] = None
        return values
    

    @field_validator("registration_number")
    def validate_tn_vehicle_number(cls, v):
        pattern = r'^TN\s?\d{1,2}\s?[A-Z]{1,2}\s?\d{1,4}$'
        if not re.match(pattern, v.upper().replace(' ', '')):
            raise ValueError("Invalid Tamil Nadu vehicle number format. Expected: TN XX YY XXXX")
        return v.upper().replace(' ', '')  

    @model_validator(mode='after')
    def validate_rows_based_on_type(self):
        return self

class BusCreate(BusBase):
    pass

class BusUpdate(BaseModel):
    bus_name: Optional[str] = Field(None, max_length=50)
    registration_number: Optional[str] = Field(None, max_length=50)
    bus_type_id: Optional[int] = None
    layout_id: Optional[int] = None
    seater_rows: Optional[int] = Field(None, ge=0)
    sleeper_rows: Optional[int] = Field(None, ge=0)
    default_seater_price: Optional[float] = Field(None, ge=0)
    default_sleeper_price: Optional[float] = Field(None, ge=0)

    @field_validator("registration_number")
    def validate_tn_vehicle_number(cls, v):
        if v is not None:
            pattern = r'^TN\s?\d{1,2}\s?[A-Z]{1,2}\s?\d{1,4}$'
            if not re.match(pattern, v.upper().replace(' ', '')):
                raise ValueError("Invalid Tamil Nadu vehicle number format. Expected: TN XX YY XXXX")
            return v.upper().replace(' ', '')
        return v

class BusResponse(BusBase):
    bus_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

# ---------- Seat Schemas ----------

class SeatBase(BaseModel):
    row_no: int
    col_no: int
    seat_label: str
    berth: str | None
    seat_type: str
    price: float
    status: str

class SeatOut(SeatBase):
    seat_id: int
    bus_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SeatUpdate(BaseModel):
    price: float
# ---------- Amenity Schemas ----------

class AmenityBase(BaseModel):
    amenity_name: str = Field(..., max_length=50)

class AmenityCreate(AmenityBase):
    pass

class AmenityUpdate(BaseModel):
    amenity_name: Optional[str] = Field(None, max_length=50)

class AmenityOut(AmenityBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ---------- BusAmenity Schemas ----------

class AmenitySchema(BaseModel):
    id: int
    amenity_name: str

    class Config:
        orm_mode = True

class BusSchema(BaseModel):
    bus_id: int
    bus_name: str
    registration_number: str
    amenities: Optional[List[AmenitySchema]] = []

    class Config:
        orm_mode = True
