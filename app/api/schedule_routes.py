from fastapi import APIRouter, Depends, Form, Query, UploadFile, File, HTTPException,status
from sqlalchemy.orm import Session
from typing import Literal
from datetime import date
from app.dependencies import get_db
from app.schemas.schedule import *
from app.crud import schedule_crud
from app.utils.jwtbearer import get_current_admin_user

router = APIRouter(prefix="/schedule", tags=["Schedule Management"])

# ==============================
# === DRIVER ===
# ==============================
@router.post("/drivers", response_model=DriverRead)
async def create_driver(
    driver_name: str = Form(...),
    age: int = Form(...),
    gender: Literal["Male", "Female", "Other"] = Form(...),
    contact_number: str = Form(...),
    license: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_admin=Depends(get_current_admin_user)
):
    file_content = await license.read()
    if not file_content:
        raise HTTPException(status_code=400, detail="License file is required")

    if not contact_number.isdigit() or len(contact_number) != 10:
        raise HTTPException(status_code=400, detail="Invalid contact number")
    if age < 21 or age > 70:
        raise HTTPException(status_code=400, detail="Driver age must be between 21 and 70")

    data = {
        "driver_name": driver_name,
        "age": age,
        "gender": gender,
        "contact_number": contact_number,
        "license": file_content
    }
    return schedule_crud.create_driver(db, data)


@router.get("/drivers", response_model=list[DriverRead])
def get_drivers(db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.get_drivers(db)


@router.get("/drivers/{driver_id}", response_model=DriverRead)
def get_driver_by_id(driver_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.get_driver_by_id(db, driver_id)


@router.put("/drivers/{driver_id}", response_model=DriverRead)
async def update_driver(
    driver_id: int,
    driver_name: str = Form(...),
    age: int = Form(...),
    gender: Literal["Male", "Female", "Other"] = Form(...),
    contact_number: str = Form(...),
    license: UploadFile = File(None),
    db: Session = Depends(get_db),
    current_admin=Depends(get_current_admin_user)
):
    file_content = await license.read() if license else None
    data = {
        "driver_name": driver_name,
        "age": age,
        "gender": gender,
        "contact_number": contact_number,
        "license": file_content
    }
    return schedule_crud.update_driver(db, driver_id, data)


@router.delete("/drivers/{driver_id}")
def delete_driver(driver_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.delete_driver(db, driver_id)


# ==============================
# === CAPTAIN ===
# ==============================
@router.post("/captains", response_model=CaptainRead)
def create_captain(
    captain_name: str = Form(...),
    age: int = Form(...),
    gender: Literal["Male", "Female", "Others"] = Form(...),
    contact_number: str = Form(...),
    db: Session = Depends(get_db),
    current_admin=Depends(get_current_admin_user)
):
    if not contact_number.isdigit() or len(contact_number) != 10:
        raise HTTPException(status_code=400, detail="Invalid contact number")
    if age < 21 or age > 70:
        raise HTTPException(status_code=400, detail="Captain age must be between 21 and 70")

    data = {
        "captain_name": captain_name,
        "age": age,
        "gender": gender,
        "contact_number": contact_number
    }
    return schedule_crud.create_captain(db, data)


@router.get("/captains", response_model=list[CaptainRead])
def get_captains(db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.get_captains(db)


@router.get("/captains/{captain_id}", response_model=CaptainRead)
def get_captain_by_id(captain_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.get_captain_by_id(db, captain_id)


@router.put("/captains/{captain_id}", response_model=CaptainRead)
def update_captain(
    captain_id: int,
    captain_name: str = Form(...),
    age: int = Form(...),
    gender: Literal["Male", "Female", "Others"] = Form(...),
    contact_number: str = Form(...),
    db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)
):
    data = {
        "captain_name": captain_name,
        "age": age,
        "gender": gender,
        "contact_number": contact_number
    }
    return schedule_crud.update_captain(db, captain_id, data)


@router.delete("/captains/{captain_id}")
def delete_captain(captain_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.delete_captain(db, captain_id)


# ==============================
# === DRIVER AVAILABILITY ===
# ==============================
@router.post("/driver-availability", response_model=DriverAvailabilityRead)
def create_driver_availability(
    driver_id: int = Form(...),
    availability_date: date = Form(...),
    available_location: str = Form(...),
    status: Literal["Available", "Not Available"] = Form(...),
    db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)
):
    if availability_date != date.today():
        raise HTTPException(status_code=400, detail="Date cannot be in the past")
    data = {"driver_id": driver_id, "availability_date": availability_date,"available_location":available_location,"status": status}
    return schedule_crud.create_driver_availability(db, data)


@router.get("/driver-availability", response_model=list[DriverAvailabilityRead])
def get_driver_availabilities(db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.get_driver_availabilities(db)


@router.put("/driver-availability/{driver_id}", response_model=DriverAvailabilityRead)
def update_driver_availability(
    driver_id: int,
    status: Literal["Available", "Not Available"] = Form(...),
    db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)
):
    return schedule_crud.update_driver_availability(db, driver_id, status)




# ==============================
# === CAPTAIN AVAILABILITY ===
# ==============================

@router.post("/captain-availability", response_model=CaptainAvailabilityRead)
def create_captain_availability(
    captain_id: int = Form(...),
    availability_date: date = Form(...),
    available_location:str=Form(...),
    status: Literal["Available", "Not Available"] = Form(...),
    db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)
):
    if availability_date != date.today() :
        raise HTTPException(status_code=400, detail="Date should only be today")
    data = {"captain_id": captain_id, "availability_date": availability_date,"available_location":available_location, "status": status}
    return schedule_crud.create_captain_availability(db, data)


@router.get("/captain-availability", response_model=list[CaptainAvailabilityRead])
def get_captain_availabilities(db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.get_captain_availabilities(db)


@router.put("/captain-availability/{captain_id}", response_model=CaptainAvailabilityRead)
def update_captain_availability(
    captain_id: int,
    status: Literal["Available", "Not Available"] = Form(...),
    db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)
):
    return schedule_crud.update_captain_availability(db, captain_id, status)




@router.post("/schedule", response_model=list[ScheduleRead])
def schedule_bus(data: ScheduleCreate, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
        return schedule_crud.create_schedule(db, data)

@router.get("/schedule", response_model=list[ScheduleRead])
def get_scheduled_bus(db: Session = Depends(get_db)):
    return schedule_crud.get_scheduled_bus(db)


@router.get("/schedule/{schedule_id}", response_model=ScheduleRead)
def get_schedule_by_id(schedule_id: int, db: Session = Depends(get_db)):
    return schedule_crud.get_schedule_by_id(db, schedule_id)

@router.put("/Assign driver and capatin/{schedule_id}/{driver_id}/{captain_id}",response_model=ScheduleRead)
def assign_driver_captain(schedule_id:int,driver_id:int,captain_id:int,db:Session=Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.assign_driver_captain_by_id(db,schedule_id,driver_id,captain_id)

@router.put("/schedule/{schedule_id}", response_model=ScheduleRead)
def update_schedule(schedule_id: int, data: ScheduleUpdate, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.update_schedule(db, schedule_id, data)

@router.delete("/schedule/{schedule_id}", response_model=dict)
def delete_schedule(schedule_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    schedule_crud.delete_schedule(db, schedule_id)
    return {"message": "Schedule deleted successfully"}

@router.get("/buses/{bus_id}/schedules", response_model=list[ScheduleRead])
def get_schedules_by_bus(bus_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.get_schedules_by_bus(db, bus_id)

@router.get("/routes/{route_id}/schedules", response_model=list[ScheduleRead])
def get_schedules_by_route(route_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.get_schedules_by_route(db, route_id)


@router.get("/drivers/{driver_id}/schedules", response_model=list[ScheduleRead])
def get_schedules_by_driver(driver_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.get_schedules_by_driver(db, driver_id)


@router.get("/captains/{captain_id}/schedules", response_model=list[ScheduleRead])
def get_schedules_by_captain(captain_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.get_schedules_by_captain(db, captain_id)

@router.get("/schedules/upcoming", response_model=list[ScheduleRead])
def get_upcoming_schedules(start_date: Optional[date] = None,
                           end_date: Optional[date] = None,
                           db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return schedule_crud.get_upcoming_schedules(db, start_date, end_date)

@router.get("/schedules/search", response_model=List[ScheduleRead])
def search_schedule_endpoint(
    source: Optional[str] = None,
    destination: Optional[str] = None,
    date: Optional[date] = None,
    bus_type: Optional[str] = None,
    ac_type: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    db: Session = Depends(get_db)
):
    return schedule_crud.search_schedules(db, source, destination, date, bus_type,ac_type, min_price, max_price)
