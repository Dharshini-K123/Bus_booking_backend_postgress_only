from sqlalchemy import Column, Integer, String, Date, Text, Time, Numeric, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from app.database import Base

class Booking(Base):
    __tablename__ = "bookings"

    booking_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    bus_id = Column(Integer, ForeignKey("buses.bus_id"), nullable=False)
    schedule_id = Column(Integer, ForeignKey("schedules.id"), nullable=False)
    date = Column(Date, nullable=False)
    time = Column(Time, nullable=False)
    boarding_point = Column(String(50), nullable=False)
    dropping_point = Column(String(50), nullable=False)
    status = Column(String(50), nullable=False, default="Booked")  # Booked/Pending/Cancelled
    price = Column(Numeric(10,2), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="bookings")
    bus = relationship("Bus", back_populates="bookings")
    schedule = relationship("Schedule", back_populates="bookings")
    booked_seats = relationship("BookedSeat", back_populates="booking", cascade="all, delete-orphan")
    booking_details = relationship("BookingDetails", back_populates="booking", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="booking", uselist=False)



class BookedSeat(Base):
    __tablename__ = "booked_seats"

    id = Column(Integer, primary_key=True, index=True)
    seat_id = Column(Integer, ForeignKey("seats.seat_id"), nullable=False)
    schedule_id = Column(Integer, ForeignKey("schedules.id"), nullable=False)
    status = Column(String(20), default="available")  # available / booked
    booking_id = Column(Integer, ForeignKey("bookings.booking_id"), nullable=True)

    seat = relationship("Seat", back_populates="booked_seats")
    schedule = relationship("Schedule", back_populates="booked_seats")
    booking = relationship("Booking", back_populates="booked_seats")


class BookingDetails(Base):
    __tablename__ = "booking_details"

    booking_details_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    booked_seat_id = Column(Integer, ForeignKey("seats.seat_id"), nullable=False)
    booked_seat_price = Column(Numeric(10,2), nullable=False)
    passenger_name = Column(String(50), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(20), nullable=False)
    contact_number = Column(String(20), nullable=False)
    email_address = Column(String(50), nullable=False)
    booking_id = Column(Integer, ForeignKey("bookings.booking_id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # Relationships
    booking = relationship("Booking", back_populates="booking_details")
    user = relationship("User")
    booked_seat = relationship("Seat")


    
class Feedback(Base):
    __tablename__ = "feedback"
    feedback_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    booking_id = Column(Integer, ForeignKey("bookings.booking_id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    rating = Column(Integer, nullable=False)  # 1 - 5
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    booking = relationship("Booking")

class Refund(Base):
    __tablename__ = "refunds"
    refund_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    booking_id = Column(Integer, ForeignKey("bookings.booking_id"), nullable=False)
    amount = Column(Numeric(10,2), nullable=False)
    status = Column(String(20), default="Pending")  # Pending, Processed, Failed
    reason = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    booking = relationship("Booking")

class RescheduleRequest(Base):
    __tablename__ = "reschedule_requests"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    booking_id = Column(Integer, ForeignKey("bookings.booking_id"), nullable=False)
    requested_date = Column(Date, nullable=False)
    requested_seat_ids = Column(String(255), nullable=True)  # CSV of seat ids (simple)
    amount_due = Column(Numeric(10,2), nullable=False, default=0)
    status = Column(String(20), default="Pending")  # Pending, Paid, Applied, Cancelled
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    booking = relationship("Booking")
