# routes/booking.py

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date as dt_date
from app.crud import booking_crud
from app.dependencies import get_db

from app.models.booking_models import Booking, RescheduleRequest
from app.schemas.booking import  BookingRead, BookingRequest, FeedbackCreate, FeedbackRead, RefundCreate, RefundRead, RescheduleRequestCreate, RescheduleRequestRead
from app.utils.jwtbearer import get_current_admin_user, get_current_user



router = APIRouter(prefix="/bookings", tags=["Bookings"])


# @router.get("/available_buses")
# def get_available_buses(
#     source: str = Query(..., description="Source location"),
#     destination: str = Query(..., description="Destination location"),
#     travel_date: date = Query(..., description="Travel date (YYYY-MM-DD)"),
#     db: Session = Depends(get_db)
# ):
#     """
#     Get all available buses for a route and date.
#     """
#     try:
#         available_buses = booking_crud.get_available_buses(db, source, destination, travel_date)
#     except ValueError as e:
#         raise HTTPException(status_code=400, detail=str(e))

#     if not available_buses:
#         raise HTTPException(status_code=404, detail="No available buses found for the given route and date.")

#     return {"count": len(available_buses), "available_buses": available_buses}

@router.get("/available-buses")
def available_buses(
    source: str = Query(..., description="Source location"),
    destination: str = Query(..., description="Destination location"),
    travel_date: dt_date = Query(..., description="Travel date (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    try:
        buses = booking_crud.get_available_buses(db, source, destination, travel_date)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not buses:
        raise HTTPException(status_code=404, detail="No available buses found.")
    return {"count": len(buses), "available_buses": buses}


# Step 2 — Bus details (seats, stops, timings)
@router.get("/buses/{schedule_id}/details")
def bus_details(schedule_id: int, db: Session = Depends(get_db)):
    bus_detail = booking_crud.get_bus_details(db, schedule_id)
    if not bus_detail:
        raise HTTPException(status_code=404, detail="Bus not found.")
    return bus_detail


# Step 3 — Boarding & dropping points
@router.get("/buses/{schedule_id}/boarding-dropping")
def boarding_dropping_points(
    schedule_id: int,
    source: str = Query(..., description="Source region"),
    destination: str = Query(..., description="Destination region"),
    db: Session = Depends(get_db)
):
    points = booking_crud.get_boarding_dropping_points(db, schedule_id, source, destination)
    if not points:
        raise HTTPException(status_code=404, detail="Bus or stops not found.")
    return points


@router.post("/book")
def book_ticket(
    booking_data: BookingRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Create a booking for the authenticated user.
    """
    user_id = current_user.id
    booking_info = booking_crud.create_booking(db, user_id, booking_data)
    return {
        "message": "Booking successful!",
        **booking_info
    }



@router.get("/", response_model=List[BookingRead])
def get_all_bookings(db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    return booking_crud.get_all_bookings(db)


@router.get("/booking/{booking_id}", response_model=BookingRead)
def get_booking_by_id(booking_id: int, db: Session = Depends(get_db),current_admin=Depends(get_current_admin_user)):
    booking = booking_crud.get_booking_by_id(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking

@router.get("/me", response_model=List[BookingRead])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    bookings = db.query(Booking).filter(Booking.user_id == current_user.id).all()
    return bookings


@router.post("/{booking_id}/reschedule", response_model=RescheduleRequestRead)
def request_reschedule(booking_id: int, req: RescheduleRequestCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    rr = booking_crud.request_reschedule(db, current_user.id, booking_id, req)
    # return reschedule request details (amount_due user must pay)
    return rr

@router.post("/{booking_id}/reschedule/confirm")
def confirm_reschedule_after_payment(booking_id: int, reschedule_request_id: int, transaction_id: Optional[int], db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    """
    Call this after payment transaction created with purpose='reschedule' and reference_id=reschedule_request_id.
    This will apply reschedule changes to booking and mark reschedule applied.
    """
    # Validate transaction exists and is success and points to this reschedule request
    from app.models.payment_models import Transaction
    rr = db.query(RescheduleRequest).filter(
        RescheduleRequest.id == reschedule_request_id,
        RescheduleRequest.booking_id == booking_id
    ).first()
    if not rr:
        raise HTTPException(status_code=404, detail="Reschedule request not found")
    
    if rr.amount_due > 0:
        if not transaction_id:
            raise HTTPException(status_code=400, detail="Transaction required for reschedule with extra charges")
        tx = db.query(Transaction).filter(
            Transaction.transaction_id == transaction_id,
            Transaction.purpose == "reschedule",
            Transaction.reference_id == reschedule_request_id,
            Transaction.booking_id == booking_id
        ).first()
        if not tx or tx.status != "Success":
            raise HTTPException(status_code=400, detail="Valid successful transaction required")
   
    booking = booking_crud.apply_reschedule_after_payment(db, booking_id, reschedule_request_id)
    return {"detail": "Reschedule applied", "booking_id": booking.booking_id}

@router.post("/{booking_id}/cancel", response_model=RefundRead)
def cancel_booking(booking_id: int, refund_info: RefundCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    refund = booking_crud.cancel_booking_and_create_refund(db, current_user.id, booking_id, refund_info)
    # At this point refund.status == 'Pending' — a separate refund processing flow should create a transaction with purpose='refund' and reference_id=refund.refund_id when processed.
    return refund

@router.post("/{booking_id}/feedback", response_model=FeedbackRead)
def add_feedback(booking_id: int, feedback: FeedbackCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    fb = booking_crud.create_feedback(db, current_user.id, booking_id, feedback)
    return fb

