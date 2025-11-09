from typing import List, Optional
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.route_models import Route, Stop, RouteStop


# ---------- Route ----------
def create_route(db: Session, data):
    route = Route(**data.model_dump())
    if route.source.lower() == route.destination.lower():
        raise HTTPException(status_code=404,detail="source and destination cannot be same")
    if route.total_distance ==0 or route.total_distance==None:
        raise HTTPException(status_code=404,detail="total_distance should be given")
    db.add(route)
    db.commit()
    db.refresh(route)
    return route
def get_all_routes(db: Session):
    return db.query(Route).all()

def get_route_by_id(db: Session, route_id: int):
    return db.query(Route).filter(Route.id == route_id).first()


def update_route(db: Session, route_id: int, data):
    route = get_route_by_id(db, route_id)
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    for key, value in data.model_dump().items():
        setattr(route, key, value)
    db.commit()
    db.refresh(route)
    return route

def delete_route(db: Session, route_id: int):
    route = get_route_by_id(db, route_id)
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    db.delete(route)
    db.commit()
    return {"message": "Route deleted successfully"}


# ---------- Stop ----------
def create_stop(db: Session, data):
    if db.query(Stop).filter((Stop.stop_name==data.stop_name) & (Stop.region==data.region) ).first():
        raise HTTPException(status_code=404,detail="stop already exists")
    stop = Stop(**data.model_dump())
    db.add(stop)
    db.commit()
    db.refresh(stop)
    return stop

def get_all_stops(db: Session):
    return db.query(Stop).all()

def get_stop_by_id(db: Session, stop_id: int):
    return db.query(Stop).filter(Stop.id == stop_id).first()


def update_stop(db: Session, stop_id: int, data):
    stop = get_stop_by_id(db, stop_id)
    if not stop:
        raise HTTPException(status_code=404, detail="Stop not found")
    for key, value in data.model_dump().items():
        setattr(stop, key, value)
    db.commit()
    db.refresh(stop)
    return stop

def delete_stop(db: Session, stop_id: int):
    stop = get_stop_by_id(db, stop_id)
    if not stop:
        raise HTTPException(status_code=404, detail="Stop not found")
    db.delete(stop)
    db.commit()
    return {"message": "Stop deleted successfully"}


# ---------- RouteStop ----------
def create_route_stop(db: Session, data):
    route_stop = RouteStop(**data.model_dump())
    if db.query(RouteStop).filter((RouteStop.route_id==route_stop.route_id)&(RouteStop.stop_id==route_stop.stop_id)&(RouteStop.stop_order==route_stop.stop_order)&(RouteStop.distance_from_source==route_stop.distance_from_source) ).first():
        raise HTTPException(status_code=400,detail="Route stop order already exists")
    

    db.add(route_stop)
    db.commit()
    db.refresh(route_stop)
    return route_stop

def get_all_route_stops(db: Session):
    return db.query(RouteStop).all()

def get_route_stop_by_id(db: Session, route_stop_id: int):
    return db.query(RouteStop).filter(RouteStop.id == route_stop_id).first()

def get_route_stops_by_route(db: Session, route_id: int):
    return db.query(RouteStop).filter(RouteStop.route_id == route_id).all()

def get_route_stops_by_stop(db: Session, stop_id: int):
    return db.query(RouteStop).filter(RouteStop.stop_id == stop_id).all()

def search_route_stop(
    db: Session,
    stop_name: Optional[str] = None,
    source: Optional[str] = None,
    destination: Optional[str] = None,
) -> List[RouteStop]:
    query = db.query(RouteStop).join(Route,RouteStop.route_id==Route.id).join(Stop,RouteStop.stop_id==Stop.id)

    if stop_name:
        query = query.filter(Stop.stop_name.ilike(f"%{stop_name}%"))
    if source:
        query = query.filter(Route.source.ilike(f"%{source}%"))
    if destination:
        query = query.filter(Route.destination.ilike(f"%{Destination}%"))
    return query.all()



def update_route_stop(db: Session, route_stop_id: int, data):
    route_stop = get_route_stop_by_id(db, route_stop_id)
    if not route_stop:
        raise HTTPException(status_code=404, detail="RouteStop not found")
    for key, value in data.model_dump().items():
        setattr(route_stop, key, value)
    db.commit()
    db.refresh(route_stop)
    return route_stop

def delete_route_stop(db: Session, route_stop_id: int):
    route_stop = get_route_stop_by_id(db, route_stop_id)
    if not route_stop:
        raise HTTPException(status_code=404, detail="RouteStop not found")
    db.delete(route_stop)
    db.commit()
    return {"message": "RouteStop deleted successfully"}
