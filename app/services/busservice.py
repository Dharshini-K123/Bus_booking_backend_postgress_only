# app/services/bus_service.py
import logging
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.bus_models import Seat, Layout, BusType, BusImage
from app.crud import bus_crud
from app.schemas.bus import BusCreate

logger = logging.getLogger(__name__)

def create_bus_with_seats(db: Session, bus_data: BusCreate):
   
    db_bus = bus_crud.create_bus(db, bus_data)

   
    layout = db.query(Layout).filter(Layout.id == db_bus.layout_id).first()
    bustype = db.query(BusType).filter(BusType.id == db_bus.bus_type_id).first()

    if not layout or not bustype:
        logger.error(" Invalid layout or bus type for bus creation.")
        raise ValueError("Invalid layout or bus type")

    logger.info(f"Creating seats for Bus {db_bus.bus_name} ({db_bus.bus_id})")

   


    seats_to_add = []
    total_rows = (db_bus.seater_rows or 0) + (db_bus.sleeper_rows or 0)

 
    for row in range(1, total_rows + 1):
        for col in range(1, layout.left_column + layout.right_column + 1):
            seat_label = f"L-R{row}C{col}"
            seat_type = "seater" if row <= (db_bus.seater_rows or 0) else "sleeper"
            price = (
                db_bus.default_seater_price
                if seat_type == "seater"
                else db_bus.default_sleeper_price
            )

            seats_to_add.append(
                Seat(
                    bus_id=db_bus.bus_id,
                    row_no=row,
                    col_no=col,
                    seat_label=seat_label,
                    seat_type=seat_type,
                    berth="lower",
                    price=price,
                    status="available",
                )
            )

    if layout.left_upper_seat_type or layout.right_upper_seat_type:
        for row in range(1, total_rows + 1):
            for col in range(1, layout.left_column + layout.right_column + 1):
                seat_label = f"U-R{row}C{col}"
                seat_type = (
                    layout.left_upper_seat_type
                    if col <= layout.left_column
                    else layout.right_upper_seat_type
                )
                price = (
                    db_bus.default_seater_price
                    if seat_type == "seater"
                    else db_bus.default_sleeper_price
                )

                seats_to_add.append(
                    Seat(
                        bus_id=db_bus.bus_id,
                        row_no=row,
                        col_no=col,
                        seat_label=seat_label,
                        seat_type=seat_type,
                        berth="upper",
                        price=price,
                        status="available",
                    )
                )

    db.add_all(seats_to_add)
    db.commit()
    logger.info(f"✅ {len(seats_to_add)} seats created for Bus ID={db_bus.bus_id}")

    db.refresh(db_bus)
    return db_bus

def get_seats_by_bus_id(db: Session, bus_id: int):
    seats = db.query(Seat).filter(Seat.bus_id == bus_id).all()
    if not seats:
        raise HTTPException(status_code=404, detail=f"No seats found for Bus ID {bus_id}")
    return seats



def update_seat_price(db: Session, bus_id: int, seat_id: int, new_price: float):
    seat = (
        db.query(Seat)
        .filter(Seat.bus_id == bus_id, Seat.seat_id == seat_id)
        .first()
    )
    if not seat:
        raise HTTPException(
            status_code=404,
            detail=f"Seat ID {seat_id} not found for Bus ID {bus_id}"
        )

    seat.price = new_price
    db.commit()
    db.refresh(seat)
    logger.info(f"Updated Seat ID={seat_id} in Bus ID={bus_id} to Price={new_price}")
    return seat



def delete_seat(db: Session, bus_id: int, seat_id: int):
    seat = (
        db.query(Seat)
        .filter(Seat.bus_id == bus_id, Seat.seat_id == seat_id)
        .first()
    )
    if not seat:
        raise HTTPException(
            status_code=404,
            detail=f"Seat ID {seat_id} not found for Bus ID {bus_id}"
        )

    db.delete(seat)
    db.commit()
    logger.info(f"Deleted Seat ID={seat_id} from Bus ID={bus_id}")
    return {"message": f"Seat {seat_id} deleted successfully"}
