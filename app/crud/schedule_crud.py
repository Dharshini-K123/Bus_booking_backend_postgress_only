from datetime import timedelta
from sqlalchemy import and_, asc, or_
from datetime import date as dt
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.bus_models import Bus, BusType
from app.models.route_models import Route
from app.models.schedule_models import (
    Driver, Captain, DriverAvailability, CaptainAvailability, Schedule
)
from app.schemas.schedule import *


# ============================================================
# ====================== DRIVER ===============================
# ============================================================
def create_driver(db: Session, data: dict):
    existing = db.query(Driver).filter(Driver.contact_number == data["contact_number"]).first()
    if existing:
        raise HTTPException(status_code=400, detail="Driver with this contact already exists")

    driver = Driver(**data)
    db.add(driver)
    db.commit()
    db.refresh(driver)
    return driver


def get_drivers(db: Session):
    return db.query(Driver).order_by(Driver.created_at.desc()).all()


def get_driver_by_id(db: Session, driver_id: int):
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    return driver


def update_driver(db: Session, driver_id: int, data: dict):
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")

    for key, value in data.items():
        if value is not None:
            setattr(driver, key, value)

    db.commit()
    db.refresh(driver)
    return driver


def delete_driver(db: Session, driver_id: int):
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")

    db.delete(driver)
    db.commit()
    return {"message": "Driver deleted successfully"}


# ============================================================
# ====================== CAPTAIN ==============================
# ============================================================
def create_captain(db: Session, data: dict):
    existing = db.query(Captain).filter(Captain.contact_number == data["contact_number"]).first()
    if existing:
        raise HTTPException(status_code=400, detail="Captain with this contact already exists")

    captain = Captain(**data)
    db.add(captain)
    db.commit()
    db.refresh(captain)
    return captain


def get_captains(db: Session):
    return db.query(Captain).order_by(Captain.created_at.desc()).all()


def get_captain_by_id(db: Session, captain_id: int):
    captain = db.query(Captain).filter(Captain.id == captain_id).first()
    if not captain:
        raise HTTPException(status_code=404, detail="Captain not found")
    return captain


def update_captain(db: Session, captain_id: int, data: dict):
    captain = db.query(Captain).filter(Captain.id == captain_id).first()
    if not captain:
        raise HTTPException(status_code=404, detail="Captain not found")

    for key, value in data.items():
        if value is not None:
            setattr(captain, key, value)

    db.commit()
    db.refresh(captain)
    return captain


def delete_captain(db: Session, captain_id: int):
    captain = db.query(Captain).filter(Captain.id == captain_id).first()
    if not captain:
        raise HTTPException(status_code=404, detail="Captain not found")

    db.delete(captain)
    db.commit()
    return {"message": "Captain deleted successfully"}


# ============================================================
# ================= DRIVER AVAILABILITY =======================
# ============================================================
def create_driver_availability(db: Session, data: dict):
    if db.query(DriverAvailability).filter((DriverAvailability.driver_id == data["driver_id"] )&(DriverAvailability.availability_date==data["availability_date"]) & (DriverAvailability.available_location==data["available_location"])).first():
        raise HTTPException(status_code=400, detail="Driver availability already exists")

    availability = DriverAvailability(**data)
    db.add(availability)
    db.commit()
    db.refresh(availability)
    return availability


def get_driver_availabilities(db: Session):
    return db.query(DriverAvailability).order_by(DriverAvailability.availability_date.desc()).all()


def get_driver_availability_by_id(db: Session, availability_id: int):
    availability = db.query(DriverAvailability).filter(DriverAvailability.id == availability_id).first()
    if not availability:
        raise HTTPException(status_code=404, detail="Driver availability not found")
    return availability


def update_driver_availability(db: Session, driver_id: int, status: str):
    availability = db.query(DriverAvailability).filter(DriverAvailability.driver_id == driver_id).first()
    if not availability:
        raise HTTPException(status_code=404, detail="Driver availability not found")

    availability.status = status
    db.commit()
    db.refresh(availability)
    return availability




# ============================================================
# ================= CAPTAIN AVAILABILITY ======================
# ============================================================

def create_captain_availability(db: Session, data: dict):
    if db.query(CaptainAvailability).filter((CaptainAvailability.captain_id == data["captain_id"])&(CaptainAvailability.availability_date==data["availability_date"])& (DriverAvailability.availability_date==data["availability_date"]) & (CaptainAvailability.available_location==data["available_location"]) ).first():
        raise HTTPException(status_code=400, detail="Captain availability already exists")
    availability = CaptainAvailability(**data)
    db.add(availability)
    db.commit()
    db.refresh(availability)
    return availability


def get_captain_availabilities(db: Session):
    return db.query(CaptainAvailability).order_by(CaptainAvailability.availability_date.desc()).all()


def get_captain_availability_by_id(db: Session, availability_id: int):
    availability = db.query(CaptainAvailability).filter(CaptainAvailability.id == availability_id).first()
    if not availability:
        raise HTTPException(status_code=404, detail="Captain availability not found")
    return availability


def update_captain_availability(db: Session, captain_id: int, status: str):
    availability = db.query(CaptainAvailability).filter(CaptainAvailability.captain_id == captain_id).first()
    if not availability:
        raise HTTPException(status_code=404, detail="Captain availability not found")

    availability.status = status
    db.commit()
    db.refresh(availability)
    return availability



def create_schedule(db: Session, schedule_data: ScheduleCreate):
    """
    Create a bus schedule (single or recurring)
    - Driver/Captain can be None at creation
    - Handles overrides
    """
    schedules_to_create = []

    # Single-date schedule
    if schedule_data.schedule_date:
        existing = db.query(Schedule).filter(
            Schedule.bus_id == schedule_data.bus_id,
            Schedule.schedule_date == schedule_data.schedule_date
        ).first()

        if existing and not schedule_data.is_override:
            raise ValueError(f"Bus already scheduled on {schedule_data.schedule_date}")
        elif existing and schedule_data.is_override:
            existing.route_id = schedule_data.route_id
            db.commit()
            db.refresh(existing)
            return existing

        schedules_to_create.append(Schedule(
            bus_id=schedule_data.bus_id,
            route_id=schedule_data.route_id,
            schedule_date=schedule_data.schedule_date,
            departure_time=schedule_data.departure_time,
            driver_id=schedule_data.driver_id,
            captain_id=schedule_data.captain_id,
            is_override=schedule_data.is_override,
            avg_speed_kmph=schedule_data.avg_speed_kmph
        ))

    # Frequency-based schedule (future implementation)
    else:
        current = schedule_data.start_date
        while current <= schedule_data.end_date:
            if current.strftime("%A") in schedule_data.frequency_days:
                schedules_to_create.append(Schedule(
                    bus_id=schedule_data.bus_id,
                    route_id=schedule_data.route_id,
                    schedule_date=current,
                    departure_time=schedule_data.departure_time,
                    driver_id=schedule_data.driver_id,
                    captain_id=schedule_data.captain_id,
                    is_override=schedule_data.is_override,
                    avg_speed_kmph=schedule_data.avg_speed_kmph
                ))
            current += timedelta(days=1)

    db.add_all(schedules_to_create)
    db.commit()
    for s in schedules_to_create:
        db.refresh(s)

    return schedules_to_create

def get_scheduled_bus(db: Session):
    return db.query(Schedule).order_by(Schedule.schedule_date.desc()).all()


def get_schedule_by_id(db: Session, schedule_id: int):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="schedule not found")
    return schedule

def get_schedules_by_bus(db: Session, bus_id: int) -> List[Schedule]:
    return db.query(Schedule).filter(Schedule.bus_id == bus_id).all()


def get_schedules_by_route(db: Session, route_id: int) -> List[Schedule]:
    return db.query(Schedule).filter(Schedule.route_id == route_id).all()


def get_schedules_by_driver(db: Session, driver_id: int) -> List[Schedule]:
    return db.query(Schedule).filter(Schedule.driver_id == driver_id).all()


def get_schedules_by_captain(db: Session, captain_id: int) -> List[Schedule]:
    return db.query(Schedule).filter(Schedule.captain_id == captain_id).all()


def get_upcoming_schedules(db: Session, start_date: Optional[date], end_date: Optional[date]) -> List[Schedule]:
    query = db.query(Schedule)
    if start_date:
        query = query.filter(Schedule.schedule_date >= start_date)
    if end_date:
        query = query.filter(Schedule.schedule_date <= end_date)
    return query.all()

def update_schedule(db: Session, schedule_id: int, data: ScheduleUpdate) -> Schedule:
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    if schedule.bookings:
        raise HTTPException(status_code=400, detail="Cannot delete/update schedule with existing bookings")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(schedule, key, value)

    db.commit()
    db.refresh(schedule)
    return schedule



def assign_driver_captain_by_id(db: Session, schedule_id: int, driver_id: int, captain_id: int) -> Schedule:
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    captain = db.query(Captain).filter(Captain.id == captain_id).first()
    
    if not driver or not captain:
        raise HTTPException(status_code=400, detail="Invalid driver or captain ID")
    
    driver_availability = db.query(DriverAvailability).filter(
    DriverAvailability.driver_id == driver_id,
    DriverAvailability.availability_date == schedule.schedule_date,
    DriverAvailability.available_location == schedule.route.source,
    DriverAvailability.status == "AVAILABLE"
).first()

    if not driver_availability:
        raise HTTPException(status_code=400, detail="Driver is not available on this date")
   
    captain_availability = db.query(CaptainAvailability).filter(
    CaptainAvailability.captain_id == captain_id,
    CaptainAvailability.availability_date == schedule.schedule_date,
    CaptainAvailability.available_location == schedule.route.source,
    CaptainAvailability.status == "AVAILABLE"
).first()

    if not captain_availability:
        raise HTTPException(status_code=400, detail="Captain is not available on this date")
       
    
    schedule.driver_id = driver_id
    schedule.captain_id = captain_id
    db.commit()
    db.refresh(schedule)
    return schedule

def delete_schedule(db: Session, schedule_id: int):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    if schedule.bookings:
        raise HTTPException(status_code=400, detail="Cannot delete/update schedule with existing bookings")

    db.delete(schedule)
    db.commit()
    return {"message": f"Schedule {schedule_id} deleted successfully"}

def search_schedules(
    db: Session,
    source: Optional[str] = None,
    destination: Optional[str] = None,
    date: Optional[date] = None,  
    bus_type: Optional[str] = None,  
    ac_type: Optional[str] = None,  
    min_price: Optional[float] = None,
    max_price: Optional[float] = None
) -> List[Schedule]:

    if date<dt.today():
        raise HTTPException(status_code=400,detail="Do not enter Past date")
    query = db.query(Schedule).join(Schedule.bus).join(Bus.bus_type).join(Schedule.route)


    if source:
        query = query.filter(Route.source.ilike(f"%{source}%"))

  
    if destination:
        query = query.filter(Route.destination.ilike(f"%{destination}%"))

    if date:
        query = query.filter(Schedule.schedule_date >= date)

 
    if bus_type:
        query = query.filter(BusType.bus_type.ilike(f"%{bus_type}%"))

    if ac_type:
        query = query.filter(BusType.ac_type.ilike(f"%{ac_type}%"))


    if min_price is not None or max_price is not None:
        price_filter = []
        if min_price is not None:
            price_filter.append(or_(Bus.default_seater_price >= min_price, Bus.default_sleeper_price >= min_price))
        if max_price is not None:
            price_filter.append(or_(Bus.default_seater_price <= max_price, Bus.default_sleeper_price <= max_price))
        query = query.filter(and_(*price_filter))

  
    query = query.order_by(asc(Schedule.schedule_date), asc(Schedule.departure_time))

    return query.all()