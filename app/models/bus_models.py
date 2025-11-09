from ctypes import ARRAY
from dataclasses import Field
from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Table, func, Numeric, LargeBinary,Boolean,UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


bus_amenity_table = Table(
    "bus_amenity",
    Base.metadata,
    Column("bus_id", Integer, ForeignKey("buses.bus_id", ondelete="CASCADE"), primary_key=True),
    Column("amenity_id", Integer, ForeignKey("amenity.id", ondelete="CASCADE"), primary_key=True),
)


class BusType(Base):
    __tablename__ = "bustypes"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    bus_type = Column(String, nullable=False)  # seater/sleeper/mixed
    ac_type = Column(String, nullable=False)   # ac/nonac
    max_seater_seats = Column(Integer, nullable=True)
    max_sleeper_seats = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
    
    # Add unique constraint to prevent duplicates
    __table_args__ = (
        UniqueConstraint('bus_type', 'ac_type', 'max_seater_seats', 'max_sleeper_seats', 
                        name='uq_bustype_config'),
    )

class Layout(Base):
    __tablename__ = "layouts"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    left_column = Column(Integer, nullable=False)
    right_column = Column(Integer, nullable=False)
    layout_name = Column(String(50), nullable=False)
    left_lower_seat_type = Column(String(50), nullable=False)
    right_lower_seat_type = Column(String(50), nullable=False)
    left_upper_seat_type = Column(String(50), nullable=True)
    right_upper_seat_type = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
    
    # Add unique constraint for layout configuration
    __table_args__ = (
        UniqueConstraint('left_column', 'right_column', 'left_lower_seat_type', 
                        'right_lower_seat_type', 'left_upper_seat_type', 
                        'right_upper_seat_type', name='uq_layout_config'),
    )

class Bus(Base):
    __tablename__ = "buses"
    
    bus_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    bus_name = Column(String(50), unique=True, nullable=False)
    registration_number = Column(String(50), unique=True, nullable=False)
    bus_type_id = Column(Integer, ForeignKey("bustypes.id"), nullable=False)
    layout_id = Column(Integer, ForeignKey("layouts.id"), nullable=False)
    seater_rows = Column(Integer, nullable=True)
    sleeper_rows = Column(Integer, nullable=True)
    default_seater_price = Column(Numeric(10, 2), nullable=True)
    default_sleeper_price = Column(Numeric(10, 2), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
    
    schedules=relationship("Schedule",back_populates="bus")
    amenities = relationship("Amenity",secondary=bus_amenity_table,back_populates="buses")
    seats = relationship("Seat", back_populates="bus", cascade="all, delete-orphan")
    images = relationship("BusImage", back_populates="bus", cascade="all, delete-orphan")
    bus_type = relationship("BusType")
    layout = relationship("Layout")
    bookings = relationship("Booking", back_populates="bus", cascade="all, delete-orphan")


class BusImage(Base):
    __tablename__ = "bus_images"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    bus_id = Column(Integer, ForeignKey("buses.bus_id"), nullable=True)
    filename = Column(String, nullable=False)
    content_type = Column(String, nullable=False)
    data = Column(LargeBinary, nullable=False) 

    bus = relationship("Bus", back_populates="images")

class Seat(Base):
    __tablename__ = "seats"

    seat_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    bus_id = Column(Integer, ForeignKey("buses.bus_id"), nullable=False)
    row_no = Column(Integer, nullable=False)
    col_no = Column(Integer, nullable=False)
    seat_label = Column(String(50), nullable=False)
    berth = Column(String, nullable=True) 
    seat_type = Column(String(50), nullable=False)  # seater/sleeper/semi-sleeper
    price = Column(Numeric(10,2), nullable=False)
    status = Column(String(20), default="available")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    bus = relationship("Bus", back_populates="seats")
    booked_seats = relationship("BookedSeat", back_populates="seat")


class Amenity(Base):
    __tablename__ = "amenity"

    id = Column(Integer, primary_key=True, index=True)
    amenity_name = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    buses = relationship("Bus",secondary=bus_amenity_table,back_populates="amenities")



# class BusAmenity(Base):
#     __tablename__ = "bus_amenity"

#     id = Column(Integer, primary_key=True, index=True)
#     bus_id = Column(Integer, ForeignKey("buses.bus_id"), nullable=False)
#     amenity_id = Column(Integer, ForeignKey("amenity.id"), nullable=False)
#     created_at = Column(DateTime(timezone=True), server_default=func.now())
#     updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

#     amenity = relationship("Amenity", back_populates="bus_amenities")
#     bus = relationship("Bus", back_populates="bus_amenities")
