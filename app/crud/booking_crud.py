# crud/booking.py

from decimal import Decimal
from fastapi import HTTPException
from sqlalchemy.orm import Session,joinedload
from datetime import datetime, timedelta

from app.models.booking_models import BookedSeat, Booking, BookingDetails, Feedback, Refund, RescheduleRequest
from app.models.bus_models import Bus
from app.models.route_models import Route, RouteStop
from app.models.schedule_models import Schedule





def calculate_arrival_time(departure_time, distance_km, avg_speed_kmph):
    travel_hours = distance_km / avg_speed_kmph
    travel_seconds = travel_hours * 3600
    dummy_date = datetime(2000, 1, 1, departure_time.hour, departure_time.minute, departure_time.second)
    arrival_datetime = dummy_date + timedelta(seconds=travel_seconds)
    return arrival_datetime.time()


def get_available_buses(db: Session, source: str, destination: str, travel_date):
    from datetime import datetime

    if travel_date < datetime.today().date():
        raise ValueError("Cannot search for buses on past dates.")

    schedules = (
        db.query(Schedule)
        .join(Schedule.route)
        .join(Schedule.bus)
        .options(
            joinedload(Schedule.bus).joinedload(Bus.seats),
            joinedload(Schedule.route).joinedload(Route.route_stops).joinedload(RouteStop.stop)
        )
        .filter(
            Schedule.schedule_date == travel_date,
            Schedule.route.has(source=source, destination=destination)
        )
        .all()
    )

    result = []
    now = datetime.now()
    for schedule in schedules:
        # Skip if bus already departed today
        if schedule.schedule_date == now.date() and schedule.departure_time <= now.time():
            continue

        route_stops = [rs.stop.region.lower() for rs in schedule.route.route_stops]
        if source.lower() not in route_stops or destination.lower() not in route_stops:
            continue

        total_seats = len(schedule.bus.seats)
        booked_count = sum(1 for seat in schedule.booked_seats if seat.status == "booked")
        available_count = total_seats - booked_count

        if available_count > 0:
            result.append({
                "bus_id": schedule.bus.bus_id,
                "bus_name": schedule.bus.bus_name,
                "bus_type": schedule.bus.bus_type.bus_type,
                "ac_type": schedule.bus.bus_type.ac_type,
                "layout_name": schedule.bus.layout.layout_name,
                "total_seats": total_seats,
                "available_seats": available_count,
                "departure_time": str(schedule.departure_time),
                "arrival_time": str(calculate_arrival_time(schedule.departure_time, schedule.route.total_distance, schedule.avg_speed_kmph)),
                "route": f"{schedule.route.source} → {schedule.route.destination}",
            })

    return result


def get_bus_details(db: Session, schedule_id: int):
    # Fetch schedule with bus, seats, route stops, and booked seats
    schedule = (
        db.query(Schedule)
        .options(
            joinedload(Schedule.bus).joinedload(Bus.seats),
            joinedload(Schedule.route).joinedload(Route.route_stops).joinedload(RouteStop.stop),
            joinedload(Schedule.booked_seats)  # load booked seats
        )
        .filter(Schedule.id == schedule_id)
        .first()
    )

    if not schedule:
        return None

    # Build a map of booked seats for this schedule
    booked_seat_ids = {seat.seat_id for seat in schedule.booked_seats if seat.status == "booked"}

    # Prepare seat information with actual status
    seats_info = []
    for seat in schedule.bus.seats:
        seat_status = "booked" if seat.seat_id in booked_seat_ids else "available"
        seats_info.append({
            "seat_id": seat.seat_id,
            "label": seat.seat_label,
            "status": seat_status,
            "price": float(seat.price)
        })

    total_seats = len(schedule.bus.seats)
    available_count = sum(1 for seat in seats_info if seat["status"] == "available")

    stops_ordered = sorted(schedule.route.route_stops, key=lambda x: x.stop_order)
    stops_list = [{"stop_name": s.stop.stop_name, "region": s.stop.region, "order": s.stop_order} for s in stops_ordered]

    return {
        "schedule_id": schedule.id,
        "bus_id": schedule.bus.bus_id,
        "bus_name": schedule.bus.bus_name,
        "bus_type": schedule.bus.bus_type.bus_type,
        "ac_type": schedule.bus.bus_type.ac_type,
        "layout_name": schedule.bus.layout.layout_name,
        "total_seats": total_seats,
        "available_seats": available_count,
        "departure_time": str(schedule.departure_time),
        "arrival_time": str(calculate_arrival_time(schedule.departure_time, schedule.route.total_distance, schedule.avg_speed_kmph)),
        "price": float(schedule.bus.default_seater_price),
        "route": f"{schedule.route.source} → {schedule.route.destination}",
        "stops": stops_list,
        "seats": seats_info
    }

def validate_passenger_info(passengers):
    for p in passengers:
        if p.age <= 0:
            raise HTTPException(status_code=400, detail=f"Invalid age for passenger {p.passenger_name}")
        if p.gender.lower() not in ["male", "female", "other"]:
            raise HTTPException(status_code=400, detail=f"Invalid gender for passenger {p.passenger_name}")
        if len(p.contact_number) < 10:
            raise HTTPException(status_code=400, detail=f"Invalid contact number for passenger {p.passenger_name}")
        if "@" not in p.email_address or "." not in p.email_address:
            raise HTTPException(status_code=400, detail=f"Invalid email address for passenger {p.passenger_name}")


def get_boarding_dropping_points(db: Session, schedule_id: int, source: str, destination: str):
    schedule = (
        db.query(Schedule)
        .join(Schedule.route)
        .join(RouteStop)
        .join(RouteStop.stop)
        .filter(Schedule.id == schedule_id)
        .first()
    )

    if not schedule:
        return None

    stops_ordered = sorted(schedule.route.route_stops, key=lambda x: x.stop_order)
    stops_list = [{"stop_name": s.stop.stop_name, "region": s.stop.region} for s in stops_ordered]

    boarding_points = [s["stop_name"] for s in stops_list if s["region"].lower() == source.lower()]
    dropping_points = [s["stop_name"] for s in stops_list if s["region"].lower() == destination.lower()]

    return {"bus_id": schedule_id, "boarding_points": boarding_points, "dropping_points": dropping_points}





def create_booking(db: Session, user_id: int, booking_data):
    # Fetch schedule with bus, seats, and route stops
    schedule = db.query(Schedule).options(
        joinedload(Schedule.bus).joinedload(Bus.seats),
        joinedload(Schedule.route).joinedload(Route.route_stops).joinedload(RouteStop.stop)
    ).filter(Schedule.id == booking_data.schedule_id).first()

    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    # Validate schedule date & status
    if schedule.schedule_date < datetime.date.today():
        raise HTTPException(status_code=400, detail="Cannot book past schedule")
    if getattr(schedule, "status", "active") != "active":
        raise HTTPException(status_code=400, detail="Schedule is not active")

    # Map stop IDs to stop names
    stop_map = {rs.stop.id: rs.stop.stop_name for rs in schedule.route.route_stops}
    boarding_point_name = stop_map.get(booking_data.boarding_point_id)
    dropping_point_name = stop_map.get(booking_data.dropping_point_id)

    if not boarding_point_name or not dropping_point_name:
        raise HTTPException(status_code=400, detail="Invalid boarding or dropping point")

    # Ensure number of seats matches number of passengers
    if len(booking_data.seat_ids) != len(booking_data.passengers):
        raise HTTPException(400, "Number of seats must match number of passengers")

    # Validate seats belong to the bus
    bus_seat_ids = [seat.seat_id for seat in schedule.bus.seats]
    for seat_id in booking_data.seat_ids:
        if seat_id not in bus_seat_ids:
            raise HTTPException(400, f"Seat ID {seat_id} is invalid for this bus")

    # Check seat availability (lock for safety)
    booked_seats = db.query(BookedSeat).filter(
        BookedSeat.schedule_id == schedule.id,
        BookedSeat.seat_id.in_(booking_data.seat_ids),
        BookedSeat.status == "booked"
    ).with_for_update().all()

    if booked_seats:
        raise HTTPException(400, detail="Some seats are already booked")

    # Calculate seat prices and total price
    seat_prices = {seat.seat_id: float(seat.price) for seat in schedule.bus.seats if seat.seat_id in booking_data.seat_ids}
    total_price = sum(seat_prices.values())

    try:
        # Start single transaction
        booking = Booking(
            user_id=user_id,
            bus_id=schedule.bus_id,
            schedule_id=schedule.id,
            date=schedule.schedule_date,
            time=schedule.departure_time,
            boarding_point=boarding_point_name,
            dropping_point=dropping_point_name,
            status="Booked",
            price=Decimal(total_price)
        )
        db.add(booking)
        db.flush()  # Flush to get booking.booking_id without committing yet

        # Create BookedSeat records
        for seat_id in booking_data.seat_ids:
            booked_seat = BookedSeat(
                seat_id=seat_id,
                schedule_id=schedule.id,
                booking_id=booking.booking_id,
                status="booked"
            )
            db.add(booked_seat)

        # Create BookingDetails for passengers
        for idx, passenger in enumerate(booking_data.passengers):
            seat_id = booking_data.seat_ids[idx]
            if not passenger.passenger_name or not passenger.age or not passenger.gender:
                raise HTTPException(400, "Passenger info incomplete")
            detail = BookingDetails(
                user_id=user_id,
                booked_seat_id=seat_id,
                booked_seat_price=Decimal(seat_prices[seat_id]),
                passenger_name=passenger.passenger_name,
                age=passenger.age,
                gender=passenger.gender,
                contact_number=passenger.contact_number,
                email_address=passenger.email_address,
                booking_id=booking.booking_id
            )
            db.add(detail)

        db.commit()  # Commit everything at once
        db.refresh(booking)

    except Exception as e:
        db.rollback()
        raise HTTPException(500, f"Booking failed: {str(e)}")

    # Prepare confirmation info
    booked_seats_info = [{"seat_id": seat_id, "price": seat_prices[seat_id]} for seat_id in booking_data.seat_ids]

    return {
        "user_id": user_id,
        "booking_id": booking.booking_id,
        "bus_name": schedule.bus.bus_name,
        "departure_time": str(schedule.departure_time),
        "boarding_point": boarding_point_name,
        "dropping_point": dropping_point_name,
        "total_price": total_price,
        "seats": booked_seats_info,
        "passengers": booking_data.passengers,
        "message": "Booking successful!"
    }


def get_all_bookings(db: Session):
    return db.query(Booking).all()


def get_booking_by_id(db: Session, booking_id: int):
    return db.query(Booking).filter(Booking.booking_id == booking_id).first()


def update_booking(db: Session, booking_id: int, update_data: dict):
    booking = get_booking_by_id(db, booking_id)
    if not booking:
        return None
    for key, value in update_data.items():
        setattr(booking, key, value)
    db.commit()
    db.refresh(booking)
    return booking


def delete_booking(db: Session, booking_id: int):
    booking = get_booking_by_id(db, booking_id)
    if booking:
        db.delete(booking)
        db.commit()
        return True
    return False




def get_user_bookings_split(db: Session, user_id: int):
    today = datetime.utcnow().date()
    # upcoming: date >= today and not cancelled
    upcoming = db.query(Booking)\
        .options(joinedload(Booking.booking_details))\
        .filter(Booking.user_id == user_id, Booking.date >= today, Booking.status != "Cancelled")\
        .order_by(Booking.date.asc()).all()

    # past bookings: date < today OR status == Cancelled
    past = db.query(Booking)\
        .options(joinedload(Booking.booking_details))\
        .filter(Booking.user_id == user_id)\
        .filter( (Booking.date < today) | (Booking.status == "Cancelled") )\
        .order_by(Booking.date.desc()).all()

    return {"upcoming": upcoming, "past": past}

def create_feedback(db: Session, user_id: int, booking_id: int, feedback_data):
    # ensure booking exists and is past
    booking = db.query(Booking).filter(Booking.booking_id == booking_id, Booking.user_id == user_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.date >= datetime.utcnow().date():
        raise HTTPException(status_code=400, detail="Can only add feedback for past bookings")

    # ensure no existing feedback
    existing = db.query(Feedback).filter(Feedback.booking_id == booking_id, Feedback.user_id == user_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Feedback already submitted")

    feedback = Feedback(
        booking_id=booking_id,
        user_id=user_id,
        rating=feedback_data.rating,
        comment=feedback_data.comment
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return feedback


def request_reschedule(db: Session, user_id: int, booking_id: int, request_data):
    # fetch booking
    booking = db.query(Booking).filter(
        Booking.booking_id == booking_id,
        Booking.user_id == user_id
    ).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.status == "Cancelled":
        raise HTTPException(status_code=400, detail="Cannot reschedule a cancelled booking")

# fetch schedule for requested date and same bus
    schedule = db.query(Schedule).options(joinedload(Schedule.bus).joinedload(Bus.seats)) \
             .filter(Schedule.bus_id == booking.bus_id,
                     Schedule.schedule_date == request_data.requested_date).first()

    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not available on requested date")

    # seat price map
    seat_price_map = {s.seat_id: float(s.price) for s in schedule.bus.seats}
    new_price = Decimal(0)

    if request_data.requested_seat_ids:
        # check already booked seats
        booked_seats = db.query(BookedSeat.seat_id).filter(
            BookedSeat.schedule_id == schedule.id,
            BookedSeat.status == "booked"
        ).all()
        booked_ids = {b[0] for b in booked_seats}

        for sid in request_data.requested_seat_ids:
            if sid not in seat_price_map:
                raise HTTPException(status_code=400, detail=f"Seat {sid} does not exist on this bus")
            if sid in booked_ids:
                raise HTTPException(status_code=400, detail=f"Seat {sid} is already booked")
            new_price += Decimal(seat_price_map[sid])
    else:
        # same seats as before
        new_price = booking.price

    current_price = booking.price
    extra = Decimal(new_price) - Decimal(current_price)
    if extra < 0:
        extra = Decimal(0)  # business rule: no refund

    # store seat ids as CSV
    request_csv = ",".join(map(str, request_data.requested_seat_ids)) if request_data.requested_seat_ids else None

    # create reschedule request
    rr = RescheduleRequest(
        booking_id=booking_id,
        requested_date=request_data.requested_date, # if needed
        requested_seat_ids=request_csv,
        amount_due=extra,
        status="Pending"
    )
    db.add(rr)
    db.commit()
    db.refresh(rr)

    # convert CSV to list for response
    if rr.requested_seat_ids:
        rr.requested_seat_ids = [int(x) for x in rr.requested_seat_ids.split(",") if x]
    else:
        rr.requested_seat_ids = []

    # mark booking as 'Pending' only if extra > 0
    if extra > 0:
        booking.status = "Pending"
        db.commit()

    return rr

def apply_reschedule_after_payment(db: Session, booking_id: int, reschedule_request_id: int):
    # called when payment transaction with purpose='reschedule' created and status == Success
    booking = db.query(Booking).filter(Booking.booking_id == booking_id).first()
    rr = db.query(RescheduleRequest).filter(RescheduleRequest.id == reschedule_request_id, RescheduleRequest.booking_id == booking_id).first()
    if not booking or not rr:
        raise HTTPException(status_code=404, detail="Booking or reschedule request not found")

    if rr.status != "Pending":
        raise HTTPException(status_code=400, detail="Reschedule request not pending")

    # update booking date/time
    booking.date = rr.requested_date

    # if seats changed, update BookedSeat and BookingDetails
    if rr.requested_seat_ids:
        requested_ids = [int(x) for x in rr.requested_seat_ids.split(",") if x]
        # release old booked seats & create new BookedSeat entries
        # simple approach: mark previous booked_seats as booking_id null and status 'available' then create new booked seats
        old_booked = db.query(BookedSeat).filter(BookedSeat.booking_id == booking.booking_id).all()
        for ob in old_booked:
            ob.booking_id = None
            ob.status = "available"
        for sid in requested_ids:
            new_bs = BookedSeat(seat_id=sid, schedule_id=booking.schedule_id, booking_id=booking.booking_id, status="booked")
            db.add(new_bs)
        # update booking details prices - naive: update existing booking_details entries seat ids & prices if same length
        details = db.query(BookingDetails).filter(BookingDetails.booking_id == booking.booking_id).all()
        seat_price_map = {s.seat_id: float(s.price) for s in booking.bus.seats}
        for idx, d in enumerate(details):
            if idx < len(requested_ids):
                d.booked_seat_id = requested_ids[idx]
                d.booked_seat_price = Decimal(seat_price_map.get(requested_ids[idx], float(d.booked_seat_price)))
    # mark statuses
    rr.status = "Applied"
    booking.status = "Rescheduled"
    # update booking price if amount_due > 0 (assume new price recalculated elsewhere) — for safety keep price same + amount_due
    if rr.amount_due and rr.amount_due > 0:
        booking.price = booking.price + Decimal(rr.amount_due)
    db.commit()
    db.refresh(booking)
    return booking

def cancel_booking_and_create_refund(db: Session, user_id: int, booking_id: int, refund_data):
    booking = db.query(Booking).filter(Booking.booking_id == booking_id, Booking.user_id == user_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.status == "Cancelled":
        raise HTTPException(status_code=400, detail="Booking already cancelled")

    # Business rule: compute refund amount (simple full refund minus cancellation fee)
    # e.g., cancellation_fee = 10% of price if cancelled less than 24 hours, else 5% — example policy
    from datetime import datetime, timedelta
    now = datetime.utcnow()
    booking_dt = datetime.combine(booking.date, booking.time)
    hours_before = (booking_dt - now).total_seconds() / 3600 if booking_dt > now else 0
    cancellation_fee_percentage = 0.10 if hours_before < 24 else 0.05
    cancellation_fee = (Decimal(booking.price) * Decimal(cancellation_fee_percentage)).quantize(Decimal("0.01"))
    refund_amount = (Decimal(booking.price) - cancellation_fee).quantize(Decimal("0.01"))
    # mark booking cancelled
    booking.status = "Cancelled"
    db.commit()

    refund = Refund(
        booking_id=booking_id,
        amount=refund_amount,
        status="Pending",
        reason=refund_data.reason
    )
    db.add(refund)
    db.commit()
    db.refresh(refund)
    return refund