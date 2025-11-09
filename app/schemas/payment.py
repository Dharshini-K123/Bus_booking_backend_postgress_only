# app/schemas/payment.py
from pydantic import BaseModel
from datetime import date
from typing import Optional

class PaymentModeCreate(BaseModel):
    payment_mode_name: str

class TransactionCreate(BaseModel):
    booking_id: Optional[int] = None
    payment_mode_id: int
    amount: float
    status: Optional[str] = "Success"
    purpose: Optional[str] = None   # 'booking','reschedule','refund'
    reference_id: Optional[int] = None

class TransactionResponse(BaseModel):
    transaction_id: int
    booking_id: Optional[int]
    payment_mode_id: int
    amount: float
    date: date
    status: str
    purpose: Optional[str] = None
    reference_id: Optional[int] = None

    class Config:
        from_attributes = True
