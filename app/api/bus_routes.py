from fastapi.responses import Response
from typing import List, Literal, Optional
from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Form,Query
from sqlalchemy.orm import Session
from app.crud import bus_crud
from app.schemas.bus import (
    AmenityCreate, AmenityOut, AmenitySchema, AmenityUpdate,
    BusCreate, BusImageResponse, BusResponse, BusSchema,
    BusTypeCreate, BusTypeRead, BusUpdate,
    LayoutCreate, LayoutRead, SeatOut, SeatUpdate
)
from app.dependencies import get_db
from app.models.bus_models import Bus, BusImage, BusType, Layout
from app.services import busservice
from app.services.busservice import create_bus_with_seats
from app.utils.jwtbearer import get_current_admin_user, get_current_user

bustype_router = APIRouter(prefix="/bus", tags=["Bus Type"])

# ---------------------- BUS TYPE ----------------------

@bustype_router.post("/bustype", response_model=BusTypeRead)
def create_bustype_endpoint(
    bus_type: Literal["seater","sleeper","mixed"]=Form(...),
    ac_type: Literal["ac","nonac"]=Form(...),
    max_seater_seats: Optional[int] = Form(None),
    max_sleeper_seats: Optional[int] = Form(None),
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin_user)
):
    try:
        bustype_data = BusTypeCreate(
            bus_type=bus_type,
            ac_type=ac_type,
            max_seater_seats=max_seater_seats,
            max_sleeper_seats=max_sleeper_seats
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    return bus_crud.create_bustype(db, bustype_data)


@bustype_router.get("/bustype", response_model=list[BusTypeRead])
def get_all_bustypes_endpoint(db: Session = Depends(get_db)):
    return bus_crud.get_all_bustypes(db)


@bustype_router.get("/bustype/{bustype_id}", response_model=BusTypeRead)
def get_bustype_endpoint(bustype_id: int, db: Session = Depends(get_db)):
    bustype = bus_crud.get_bustype_by_id(db, bustype_id)
    if not bustype:
        raise HTTPException(status_code=404, detail="BusType not found")
    return bustype

@bustype_router.get("/bustype/search", response_model=List[BusTypeRead])
def search_users_endpoint(
    bus_type: Optional[str] = Query(None, description="Search by bus type"),
    ac_type: Optional[str] = Query(None, description="Search by ac type"),
    max_seater_seats: Optional[int] = Query(None, description="Search by maximum seater seats"),
    max_sleeper_seats: Optional[int] = Query(None, description="Search by maximum sleeper seats"),
    db: Session = Depends(get_db),
    current_user: BusType= Depends(get_current_admin_user)
):
    bus_type = bus_crud.search_bus_type(db, bus_type, ac_type, max_seater_seats, max_sleeper_seats)

    if not bus_type:
        raise HTTPException(status_code=404, detail="No bus type found for the given criteria")

    return bus_type
@bustype_router.put("/bustype/{bustype_id}", response_model=BusTypeRead)
def update_bustype_endpoint(
    bustype_id: int, 
    bustype_data: BusTypeCreate, 
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin_user)
):
    return bus_crud.update_bustype(db, bustype_id, bustype_data)


@bustype_router.delete("/bustype/{bustype_id}")
def delete_bustype_endpoint(
    bustype_id: int, 
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin_user)
):
    return bus_crud.delete_bustype(db, bustype_id)

# ---------------------- LAYOUT ----------------------
layout_router = APIRouter(prefix="/bus", tags=["Layout"])

@layout_router.post("/layout", response_model=LayoutRead)
def create_layout_endpoint(
    layout_data: LayoutCreate, 
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin_user)
):
    return bus_crud.create_layout(db, layout_data)

@layout_router.get("/layout/search", response_model=List[LayoutRead])
def search_layout_endpoint(
    layout_name: Optional[str] = Query(None, description="Search by layout"),
    left_lower_seat_type: Optional[str] = Query(None, description="Search by left column lower berth seat type"),
    right_lower_seat_type: Optional[str] = Query(None, description="Search by right column lower berth seat type"),
    left_upper_seat_type: Optional[str] = Query(None, description="Search by left upper berth seat type"),
    right_upper_seat_type:Optional[str]=Query(None,description="search by right upper berth seat type"),
    db: Session = Depends(get_db),
    current_user: Layout = Depends(get_current_admin_user)
):
    layouts = bus_crud.search_layouts(db, layout_name, left_lower_seat_type,right_lower_seat_type, left_upper_seat_type, right_upper_seat_type)

    if not layouts:
        raise HTTPException(status_code=404, detail="No layouts found for the given criteria")

    return layouts

@layout_router.get("/layout/{id}", response_model=LayoutRead)
def get_layout_endpoint(id: int, db: Session = Depends(get_db)):
    return bus_crud.get_layout(db, id)


@layout_router.get("/layout", response_model=list[LayoutRead])
def get_layouts_endpoint(db: Session = Depends(get_db)):
    return bus_crud.get_layouts(db)


@layout_router.put("/layout/{id}", response_model=LayoutRead)
def update_layout_endpoint(
    id: int, layout_data: LayoutCreate, 
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin_user)
):
    return bus_crud.update_layout(db, id, layout_data)


@layout_router.delete("/layout/{id}")
def delete_layout_endpoint(
    id: int, 
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin_user)
):
    return bus_crud.delete_layout(db, id)

# ---------------------- BUS ----------------------
bus_router = APIRouter(prefix="/bus", tags=["Bus"])

@bus_router.post("/", response_model=BusResponse)
def create_bus_endpoint(bus: BusCreate, db: Session = Depends(get_db),current_admin = Depends(get_current_admin_user)):
    return create_bus_with_seats(db, bus)


@bus_router.get("/", response_model=list[BusResponse])
def get_all_buses(db: Session = Depends(get_db)):
    return bus_crud.get_all_buses(db)

@bus_router.get("/search", response_model=List[BusResponse])
def search_buses_endpoint(
    bus_name: Optional[str] = Query(None, description="Search by bus name"),
    registration_number: Optional[str] = Query(None, description="Search by bus registration  number"),
    bus_type: Optional[str] = Query(None, description="Search by bus type"),
    ac_type:Optional[str]=Query(None,description="Search by ac type"),
    layout_name: Optional[str] = Query(None, description="Search by layout"),
    max_price:Optional[float]=Query(None,description="search by maximum price of the bus"),
    db: Session = Depends(get_db),
    current_user: Bus = Depends(get_current_admin_user)
):
    buses = bus_crud.search_buses(db, bus_name, registration_number, bus_type,ac_type, layout_name,max_price)

    if not buses:
        raise HTTPException(status_code=404, detail="No buses found for the given criteria")

    return buses

@bus_router.get("/{bus_id}", response_model=BusResponse)
def get_bus(bus_id: int, db: Session = Depends(get_db)):
    return bus_crud.get_bus_by_id(db, bus_id)


@bus_router.put("/{bus_id}", response_model=BusResponse)
def update_bus(
    bus_id: int, bus: BusUpdate, 
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin_user)
):
    return bus_crud.update_bus(db, bus_id, bus)


@bus_router.delete("/{bus_id}")
def delete_bus(bus_id: int, db: Session = Depends(get_db), current_admin = Depends(get_current_admin_user)):
    return bus_crud.delete_bus(db, bus_id)

# ---------------------- BUS IMAGE ----------------------


busimage_router = APIRouter(prefix="/bus", tags=["Bus Image"])
@busimage_router.post("/upload_bus_image", response_model=BusImageResponse)
async def upload_image(
    bus_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin_user)
):
    db_image = bus_crud.create_bus_image(db, bus_id, file)
    return {
        "id": db_image.id,
        "filename": db_image.filename,
        "content_type": db_image.content_type,
        "bus_id": db_image.bus_id,
        "message": f"Image uploaded successfully for bus ID {bus_id}"
    }

@busimage_router.get("/busimages/{bus_id}")
def get_bus_images(bus_id: int, db: Session = Depends(get_db)):
    images = bus_crud.get_image_by_bus(db, bus_id)  # returns list of images
    return [{"id": img.id, "url": f"/busimage/raw/{bus_id}/{img.id}"} for img in images]


@busimage_router.get("/busimage/raw/{bus_id}/{image_id}")
def get_bus_image_raw_by_id(
    bus_id: int,
    image_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin_user)
):
    db_image = bus_crud.get_image_by_id(db, bus_id, image_id)
    return Response(content=db_image.data, media_type=db_image.content_type)


@busimage_router.delete("/delete_busimage/{bus_id}/{image_id}")
def delete_bus_image(bus_id: int, image_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return bus_crud.delete_image(db, bus_id, image_id)

# ---------------------- SEAT ----------------------
seat_router = APIRouter(prefix="/bus", tags=["Seats"])

@seat_router.get("/{bus_id}/seats", response_model=list[SeatOut])
def get_seats_by_bus_id(bus_id: int, db: Session = Depends(get_db)):
    """Public: View seats for bus"""
    return busservice.get_seats_by_bus_id(db, bus_id)


@seat_router.put("/{bus_id}/seat/{seat_id}", response_model=SeatOut)
def update_seat_price(
    bus_id: int, seat_id: int, seat_data: SeatUpdate, 
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin_user)
):
    return busservice.update_seat_price(db, bus_id, seat_id, seat_data.price)


@seat_router.delete("/{bus_id}/seat/{seat_id}")
def delete_seat(bus_id: int, seat_id: int, db: Session = Depends(get_db), current_admin = Depends(get_current_admin_user)):
    return busservice.delete_seat(db, bus_id, seat_id)

# ---------------------- AMENITY ----------------------
amenity_router = APIRouter(prefix="/bus", tags=["Amenity"])

@amenity_router.post("/amenity/", response_model=AmenityOut)
def create_amenity(data: AmenityCreate, db: Session = Depends(get_db), current_admin = Depends(get_current_admin_user)):
    return bus_crud.create_amenity(db, data)


@amenity_router.get("/amenity/", response_model=list[AmenityOut])
def get_amenities(db: Session = Depends(get_db)):
    return bus_crud.get_all_amenities(db)


@amenity_router.get("/amenity/{amenity_id}", response_model=AmenityOut)
def get_amenity(amenity_id: int, db: Session = Depends(get_db)):
    return bus_crud.get_amenity_by_id(db, amenity_id)


@amenity_router.put("/amenity/{amenity_id}", response_model=AmenityOut)
def update_amenity(
    amenity_id: int, data: AmenityUpdate, 
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin_user)
):
    return bus_crud.update_amenity(db, amenity_id, data)


@amenity_router.delete("/amenity/{amenity_id}")
def delete_amenity(amenity_id: int, db: Session = Depends(get_db), current_admin = Depends(get_current_admin_user)):
    return bus_crud.delete_amenity(db, amenity_id)

# -------------------- Add Amenity to Bus --------------------
@amenity_router.post("/{bus_id}/add/{amenity_id}", response_model=BusSchema)
def add_amenity(bus_id: int, amenity_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return bus_crud.add_amenity_to_bus(db, bus_id, amenity_id)


# -------------------- Remove Amenity from Bus --------------------
@amenity_router.delete("/{bus_id}/remove/{amenity_id}", response_model=BusSchema)
def remove_amenity(bus_id: int, amenity_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return bus_crud.remove_amenity_from_bus(db, bus_id, amenity_id)


# -------------------- Get all amenities of a bus --------------------
@amenity_router.get("/bus/{bus_id}", response_model=List[AmenitySchema])
def bus_amenities(bus_id: int, db: Session = Depends(get_db)):
    return bus_crud.get_amenities_of_bus(db, bus_id)


# -------------------- Get all buses that have a specific amenity --------------------
@amenity_router.get("/amenity/{amenity_id}", response_model=List[BusSchema])
def buses_with_amenity(amenity_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return bus_crud.get_buses_by_amenity(db, amenity_id)