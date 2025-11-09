from pydantic import BaseModel
from typing import List, Optional
from datetime import date, time, datetime

class BookingDetailsCreate(BaseModel):
    user_id: int
    booked_seat_id: int
    booked_seat_price: float
    passenger_name: str
    age: int
    gender: str
    contact_number: str
    email_address: str

class BookingDetailsRead(BookingDetailsCreate):
    booking_details_id: int
    booking_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class BookingCreate(BaseModel):
    user_id: int
    bus_id: int
    schedule_id: int
    date: date
    time: time
    boarding_point: str
    dropping_point: str
    status: Optional[str] = "Booked"
    price: float
    offer_id: Optional[int] = None
    booking_details: List[BookingDetailsCreate]


class BookingRead(BookingCreate):
    booking_id: int
    user_id: int
    bus_id: int
    created_at: datetime
    updated_at: datetime
    booking_details: List[BookingDetailsRead]

    class Config:
        orm_mode = True
class BookingUpdate(BaseModel):
    date: Optional[date]
    requested_seat_ids: Optional[List[int]] = []

class PassengerInfo(BaseModel):
    passenger_name: str
    age: int
    gender: str
    contact_number: str
    email_address: str

class BookingRequest(BaseModel):
    schedule_id: int
    boarding_point_id:int
    dropping_point_id: int
    seat_ids: List[int]          # Selected seat IDs
    passengers: List[PassengerInfo]



class RescheduleRequestCreate(BaseModel):
    requested_date: Optional[date]
    requested_seat_ids: Optional[List[int]] = []

class RescheduleRequestRead(BaseModel):
    id: int
    booking_id: int
    requested_date: date
    requested_seat_ids: List[int]=[]
    amount_due: float
    status: str
    created_at: datetime

    class Config:
        orm_mode = True

class RefundCreate(BaseModel):
    reason: Optional[str] = None

class RefundRead(BaseModel):
    refund_id: int
    booking_id: int
    amount: float
    status: str
    reason: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True

class FeedbackCreate(BaseModel):
    rating: int
    comment: Optional[str] = None

class FeedbackRead(BaseModel):
    feedback_id: int
    booking_id: int
    user_id: int
    rating: int
    comment: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True
