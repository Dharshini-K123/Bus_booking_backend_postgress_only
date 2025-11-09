

from typing import List, Optional
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.bus_models import Amenity, Bus, BusType, Layout,BusImage,Seat
from app.schemas.bus import AmenityCreate, AmenityUpdate, BusCreate, BusTypeCreate, BusUpdate, LayoutCreate
from sqlalchemy import func



def create_bustype(db: Session, bustype_data: BusTypeCreate):
    if db.query(BusType).filter((BusType.bus_type==bustype_data.bus_type)&(BusType.ac_type==bustype_data.ac_type)&(BusType.max_seater_seats==bustype_data.max_seater_seats)&(BusType.max_sleeper_seats==bustype_data.max_sleeper_seats) ).first():
        raise HTTPException(status_code=400,detail="bus type already exists")
    db_busType=BusType(**bustype_data.model_dump())
    db.add(db_busType)
    db.commit()
    db.refresh(db_busType)
    return db_busType
    
def get_all_bustypes(db: Session):
    return db.query(BusType).all()


def get_bustype_by_id(db: Session, bustype_id: int):
    return db.query(BusType).filter(BusType.id == bustype_id).first()

def search_bus_type(
    db: Session,
    bus_type: Optional[str] = None,
    ac_type: Optional[str] = None,
    max_seater_seats: Optional[int] = None,
    max_sleeper_seats: Optional[int] = None
) -> List[BusType]:
    query = db.query(BusType)

    if bus_type:
        query = query.filter(BusType.bus_type.ilike(f"%{bus_type}%"))
    if ac_type:
        query = query.filter(BusType.ac_type.ilike(f"%{ac_type}%"))
    if max_seater_seats:
        query = query.filter(BusType.max_seater_seats>=max_seater_seats)
    if max_sleeper_seats:
        query = query.filter(BusType.max_sleeper_seats>=max_sleeper_seats)
    return query.all()

def update_bustype(db: Session, bustype_id: int, bustype_data: BusTypeCreate):
    bustype = db.query(BusType).filter(BusType.id == bustype_id).first()
    if not bustype:
        return None
    bustype.name = bustype_data.name
    bustype.bus_type = bustype_data.bus_type
    bustype.ac_type = bustype_data.ac_type
    bustype.max_seater_seats = bustype_data.max_seater_seats
    bustype.max_sleeper_seats = bustype_data.max_sleeper_seats
    db.commit()
    db.refresh(bustype)
    return bustype


def delete_bustype(db: Session, bustype_id: int):
    bustype = db.query(BusType).filter(BusType.id == bustype_id).first()
    if not bustype:
        return None
    db.delete(bustype)
    db.commit()
    return bustype


def create_layout(db: Session, layout_data: LayoutCreate):
    if db.query(Layout).filter((Layout.left_column==layout_data.left_column)&(Layout.right_column==layout_data.right_column) & (Layout.layout_name==layout_data.layout_name) & (Layout.left_lower_seat_type==layout_data.left_lower_seat_type) & (Layout.right_lower_seat_type==layout_data.left_upper_seat_type)&(Layout.right_lower_seat_type==layout_data.right_lower_seat_type)  & Layout.right_upper_seat_type==layout_data.right_upper_seat_type).first():
        raise HTTPException(status_code=403,detail="layout already exists")
    new_layout = Layout(**layout_data.model_dump())  # Use Pydantic v2
    db.add(new_layout)
    db.commit()
    db.refresh(new_layout)
    return new_layout

def get_layout(db: Session, id: int):
    return db.query(Layout).filter(Layout.id == id).first()

def get_layouts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Layout).offset(skip).limit(limit).all()

def search_layouts(
    db: Session,
    layout_name: Optional[str] = None,
    left_lower_seat_type: Optional[str] = None,
    right_lower_seat_type: Optional[str] = None,
    left_upper_seat_type: Optional[str] = None,
    right_upper_seat_type:Optional[str]=None
) -> List[Layout]:
    query = db.query(Layout)

    if layout_name:
        query = query.filter(Layout.layout_name.ilike(f"%{layout_name}%"))
    if left_lower_seat_type:
        query = query.filter(Layout.left_lower_seat_type.ilike(f"%{left_lower_seat_type}%"))
    if right_lower_seat_type:
        query = query.filter(Layout.right_lower_seat_type.ilike(f"%{right_lower_seat_type}%"))
    if left_upper_seat_type:
        query = query.filter(Layout.role_name.ilike(f"%{left_upper_seat_type}%"))
    if right_upper_seat_type:
        query=query.filter(Layout.right_upper_seat_type.ilike(f"%{right_upper_seat_type}%"))
    return query.all()

def update_layout(db: Session, id: int, layout_data: LayoutCreate):
    layout = db.query(Layout).filter(Layout.id == id).first()
    if not layout:
        return None
    for key, value in layout_data.model_dump().items():
        setattr(layout, key, value)
    db.commit()
    db.refresh(layout)
    return layout

def delete_layout(db: Session, id: int):
    layout = db.query(Layout).filter(Layout.id == id).first()
    if not layout:
        return None
    db.delete(layout)
    db.commit()
    return layout

def create_bus(db: Session, bus: BusCreate):
   


    bus_data = bus.model_dump()
    db_bus = Bus(**bus_data)
    existing_bus = db.query(Bus).filter(Bus.bus_name == bus.bus_name).first()
    if existing_bus:
        raise HTTPException(
            status_code=400,
            detail=f"Bus name '{bus.bus_name}' already exists. Please choose another."
        )
    existing_registration_number = db.query(Bus).filter(Bus.registration_number == bus.registration_number).first()
    if existing_registration_number:
        raise HTTPException(
            status_code=400,
            detail=f"Bus name '{bus.registration_number}' already exists. Please choose another."
        )
    bus_type_obj = db.query(BusType).filter(BusType.id == db_bus.bus_type_id).first()
    layout_obj = db.query(Layout).filter(Layout.id == db_bus.layout_id).first()

    if not bus_type_obj or not layout_obj:
        raise HTTPException(status_code=400, detail="Invalid BusType or Layout ID")

    bus_type = bus_type_obj.bus_type.lower()
    seat_types = [
        layout_obj.left_lower_seat_type,
        layout_obj.right_lower_seat_type,
        layout_obj.left_upper_seat_type,
        layout_obj.right_upper_seat_type
    ]

    if bus_type == "seater":
        if any(st is not None and st != "seater" for st in seat_types):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Layout seat types must all be 'seater' for a seater bus type."
            )
        if db_bus.default_seater_price in (None, 0):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="default seater price should be given"
            )
        if db_bus.default_sleeper_price not in (None, 0):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="default sleeper price should not be given"
            )

    elif bus_type == "sleeper":
        if any(st is not None and st != "sleeper" for st in seat_types):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Layout seat types must all be 'sleeper' for a sleeper bus type."
            )
        if db_bus.default_sleeper_price in (None, 0):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="default sleeper price should be given"
            )
        if db_bus.default_seater_price not in (None, 0):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="default seater price should not be given"
            )

    db.add(db_bus)
    db.commit()
    db.refresh(db_bus)
    return db_bus


def get_all_buses(db: Session):
    return db.query(Bus).all()


def get_bus_by_id(db: Session, bus_id: str):
    return db.query(Bus).filter(Bus.bus_id == bus_id).first()

def search_buses(
    db: Session,
    bus_name: Optional[str] = None,
    registration_number: Optional[str] = None,
    bus_type: Optional[str] = None,
    ac_type: Optional[str] = None,
    layout_name: Optional[str] = None,
    max_price:Optional[float]=None
) -> List[Bus]:
    query = db.query(Bus).join(BusType, Bus.bus_type_id == BusType.id).join(Layout,Bus.layout_id==Layout.id)

    if bus_name:
        query = query.filter(Bus.bus_name.ilike(f"%{bus_name}%"))
    if registration_number:
        query = query.filter(Bus.registration_number.ilike(f"%{registration_number}%"))
    if bus_type:
        query = query.filter(BusType.bus_type.ilike(f"%{bus_type}%"))
    if ac_type:
        query = query.filter(BusType.ac_type.ilike(f"%{ac_type}%"))

    if layout_name:
        query = query.filter(Layout.layout_name.ilike(f"%{layout_name}%"))
    if max_price:
        query=query.filter((Bus.default_seater_price<=max_price) |( Bus.default_sleeper_price<=max_price))

    return query.all()

def update_bus(db: Session, bus_id: str, bus_update: BusUpdate):
    db_bus = db.query(Bus).filter(Bus.bus_id == bus_id).first()
    if not db_bus:
        return None
    for key, value in bus_update.dict(exclude_unset=True).items():
        setattr(db_bus, key, value)
    db.commit()
    db.refresh(db_bus)
    return db_bus

def delete_bus(db: Session, bus_id: str):
    db_bus = db.query(Bus).filter(Bus.bus_id == bus_id).first()
    if db_bus:
        db.delete(db_bus)
        db.commit()
        return True
    return False


# ---------- Bus Image CRUD ----------

def create_bus_image(db: Session, bus_id: int, file):
    contents = file.file.read()
    db_image = BusImage(
        bus_id=bus_id,
        filename=file.filename,
        content_type=file.content_type,
        data=contents
    )
    db.add(db_image)
    db.commit()
    db.refresh(db_image)
    return db_image


def get_image_by_bus(db: Session, bus_id: int):
    db_image = db.query(BusImage).filter(BusImage.bus_id == bus_id).all()
    if not db_image:
        raise HTTPException(status_code=404, detail=f"No image found for bus ID {bus_id}")
    return db_image


def get_image_by_id(db: Session, bus_id: int, image_id: int):
    db_image = (
        db.query(BusImage)
        .filter(BusImage.bus_id == bus_id, BusImage.id == image_id)
        .first()
    )
    if not db_image:
        raise HTTPException(
            status_code=404,
            detail=f"No image found for bus ID {bus_id} with image ID {image_id}"
        )
    return db_image


def delete_image(db: Session, bus_id: int, image_id: int):
    db_image = (
        db.query(BusImage)
        .filter(BusImage.bus_id == bus_id, BusImage.id == image_id)
        .first()
    )
    if not db_image:
        raise HTTPException(status_code=404, detail="Bus image not found for given IDs")

    db.delete(db_image)
    db.commit()
    return {"message": f"Image ID {image_id} for bus ID {bus_id} deleted successfully"}

# ---------- Amenity CRUD ----------

def create_amenity(db: Session, data: AmenityCreate):
    db_amenity = Amenity(**data.model_dump())
    if db.query(Amenity).filter(func.lower(Amenity.amenity_name)==db_amenity.amenity_name.lower()).first():
        raise HTTPException(status_code=400,detail="Amenity already exists")
    db.add(db_amenity)
    db.commit()
    db.refresh(db_amenity)
    return db_amenity


def get_all_amenities(db: Session):
    return db.query(Amenity).all()


def get_amenity_by_id(db: Session, amenity_id: int):
    amenity = db.query(Amenity).filter(Amenity.id == amenity_id).first()
    if not amenity:
        raise HTTPException(status_code=404, detail="Amenity not found")
    return amenity


def update_amenity(db: Session, amenity_id: int, data: AmenityUpdate):
    amenity = db.query(Amenity).filter(Amenity.id == amenity_id).first()
    if not amenity:
        raise HTTPException(status_code=404, detail="Amenity not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(amenity, key, value)

    db.commit()
    db.refresh(amenity)
    return amenity


def delete_amenity(db: Session, amenity_id: int):
    amenity = db.query(Amenity).filter(Amenity.id == amenity_id).first()
    if not amenity:
        raise HTTPException(status_code=404, detail="Amenity not found")
    db.delete(amenity)
    db.commit()
    return {"message": "Amenity deleted successfully"}


# ---------- BusAmenity CRUD ----------
def add_amenity_to_bus(db: Session, bus_id: int, amenity_id: int):
    bus = db.query(Bus).filter(Bus.bus_id == bus_id).first()
    amenity = db.query(Amenity).filter(Amenity.id == amenity_id).first()
    if not bus or not amenity:
        raise HTTPException(status_code=400, detail="Invalid Bus ID or Amenity ID")
    
    if amenity in bus.amenities:
        raise HTTPException(status_code=400, detail="Bus already has this amenity")
    
    bus.amenities.append(amenity)
    db.commit()
    db.refresh(bus)
    return bus
def remove_amenity_from_bus(db: Session, bus_id: int, amenity_id: int):
    bus = db.query(Bus).filter(Bus.bus_id == bus_id).first()
    amenity = db.query(Amenity).filter(Amenity.id == amenity_id).first()
    if not bus or not amenity:
        raise HTTPException(status_code=400, detail="Invalid Bus ID or Amenity ID")
    
    if amenity not in bus.amenities:
        raise HTTPException(status_code=404, detail="Amenity not linked to this bus")
    
    bus.amenities.remove(amenity)
    db.commit()
    db.refresh(bus)
    return bus
def get_amenities_of_bus(db: Session, bus_id: int):
    bus = db.query(Bus).filter(Bus.bus_id == bus_id).first()
    if not bus:
        raise HTTPException(status_code=404, detail="Bus not found")
    return bus.amenities
def get_buses_by_amenity(db: Session, amenity_id: int):
    amenity = db.query(Amenity).filter(Amenity.id == amenity_id).first()
    if not amenity:
        raise HTTPException(status_code=404, detail="Amenity not found")
    return amenity.buses
