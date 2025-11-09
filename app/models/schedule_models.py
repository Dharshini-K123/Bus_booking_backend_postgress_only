from typing import List
from sqlalchemy import (
    Column, Float, Integer, String, Date, Time, Boolean,
    ForeignKey, DateTime, func, LargeBinary, ARRAY
)
from sqlalchemy.orm import relationship
from app.database import Base


class Driver(Base):
    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, index=True)
    driver_name = Column(String(50), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(10), nullable=False)
    license = Column(LargeBinary, nullable=False)
    contact_number = Column(String(15), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    availabilities = relationship("DriverAvailability", back_populates="driver")
    schedules = relationship("Schedule", back_populates="driver")


class Captain(Base):
    __tablename__ = "captains"

    id = Column(Integer, primary_key=True, index=True)
    captain_name = Column(String(50), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(10), nullable=False)
    contact_number = Column(String(15), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    availabilities = relationship("CaptainAvailability", back_populates="captain")
    schedules = relationship("Schedule", back_populates="captain")


class DriverAvailability(Base):
    __tablename__ = "driver_availabilities"

    id = Column(Integer, primary_key=True, index=True)
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=False)
    availability_date = Column(Date, nullable=False)
    available_location=Column(String(20),nullable=False)
    status = Column(String(20), default="AVAILABLE")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    driver = relationship("Driver", back_populates="availabilities")


class CaptainAvailability(Base):
    __tablename__ = "captain_availabilities"

    id = Column(Integer, primary_key=True, index=True)
    captain_id = Column(Integer, ForeignKey("captains.id"), nullable=False)
    availability_date = Column(Date, nullable=False)
    available_location=Column(String(20),nullable=False)
    status = Column(String(20), default="AVAILABLE")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    captain = relationship("Captain", back_populates="availabilities")




class Schedule(Base):
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True, index=True)
    bus_id = Column(Integer, ForeignKey("buses.bus_id"), nullable=False)
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=False)
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=True)
    captain_id = Column(Integer, ForeignKey("captains.id"), nullable=True)
    schedule_date = Column(Date, nullable=True)               
    start_date = Column(Date, nullable=True)               
    end_date = Column(Date, nullable=True)  
    frequency_days=Column(ARRAY(String),nullable=True)             
    departure_time = Column(Time(timezone=False), nullable=False)
    is_override = Column(Boolean, nullable=False, default=False)
    avg_speed_kmph = Column(Float, default=40.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    bus = relationship("Bus", back_populates="schedules")
    route = relationship("Route", back_populates="schedules")
    driver = relationship("Driver", back_populates="schedules")
    captain = relationship("Captain", back_populates="schedules")
    bookings = relationship("Booking", back_populates="schedule", cascade="all, delete-orphan")
    booked_seats = relationship("BookedSeat", back_populates="schedule", cascade="all, delete-orphan")



