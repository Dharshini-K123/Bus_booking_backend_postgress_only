from sqlalchemy import Column, Integer, String, Date, Numeric, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship

from app.database import Base



class PaymentMode(Base):
    __tablename__ = "payment_mode"
    payment_mode_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    payment_mode_name = Column(String(50), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, onupdate=func.now())

    transactions = relationship("Transaction", back_populates="payment_mode")


class Transaction(Base):
    __tablename__ = "transaction"
    transaction_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    payment_mode_id = Column(Integer, ForeignKey("payment_mode.payment_mode_id"), nullable=False)
    booking_id = Column(Integer, ForeignKey("bookings.booking_id"), nullable=True)  # may be null for refunds or other ops
    date = Column(Date, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    status = Column(String(20), default="Success")  # Success, Pending, Failed, Refunded
    purpose = Column(String(50), nullable=True)  # e.g. 'booking','reschedule','refund'
    reference_id = Column(Integer, nullable=True)  # optional pointer to refund/reschedule record id
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, onupdate=func.now())

    payment_mode = relationship("PaymentMode", back_populates="transactions")
    booking = relationship("Booking", back_populates="transactions")