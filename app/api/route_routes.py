from typing import List, Optional
from app.models.route_models import Route, RouteStop, Stop
from fastapi import APIRouter, Depends, HTTPException,Query
from sqlalchemy.orm import Session
from app.dependencies import get_db
from app.utils.jwtbearer import get_current_admin_user, get_current_user
from app.schemas.route import RouteCreate, RouteUpdate, RouteOut, StopCreate, StopUpdate, StopOut, RouteStopCreate, RouteStopUpdate, RouteStopOut
from app.crud import route_crud

route_router = APIRouter(prefix="/routes", tags=["Routes"])

# ---------- Routes ----------
@route_router.post("/", response_model=RouteOut)
def create_route(data: RouteCreate, db: Session = Depends(get_db), current_admin = Depends(get_current_admin_user)):
    return route_crud.create_route(db, data)

@route_router.get("/", response_model=list[RouteOut])
def get_routes(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return route_crud.get_all_routes(db)

@route_router.get("/{route_id}", response_model=RouteOut)
def get_route(route_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    route = route_crud.get_route_by_id(db, route_id)
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    return route

@route_router.put("/{route_id}", response_model=RouteOut)
def update_route(route_id: int, data: RouteUpdate, db: Session = Depends(get_db), current_admin = Depends(get_current_admin_user)):
    return route_crud.update_route(db, route_id, data)

@route_router.delete("/{route_id}")
def delete_route(route_id: int, db: Session = Depends(get_db), current_admin = Depends(get_current_admin_user)):
    return route_crud.delete_route(db, route_id)


# ---------- Stops ----------
stop_router = APIRouter(prefix="/routes", tags=["stops"])

@stop_router.post("/stops/", response_model=StopOut)
def create_stop(data: StopCreate, db: Session = Depends(get_db), current_admin = Depends(get_current_admin_user)):
    return route_crud.create_stop(db, data)

@stop_router.get("/stops/", response_model=list[StopOut])
def get_stops(db: Session = Depends(get_db)):
    return route_crud.get_all_stops(db)


@stop_router.get("/stops/{stop_id}", response_model=StopOut)
def get_stop(stop_id: int, db: Session = Depends(get_db)):
    stop = route_crud.get_stop_by_id(db, stop_id)
    if not stop:
        raise HTTPException(status_code=404, detail="Stop not found")
    return stop

@stop_router.put("/stops/{stop_id}", response_model=StopOut)
def update_stop(stop_id: int, data: StopUpdate, db: Session = Depends(get_db), current_admin = Depends(get_current_admin_user)):
    return route_crud.update_stop(db, stop_id, data)

@stop_router.delete("/stops/{stop_id}")
def delete_stop(stop_id: int, db: Session = Depends(get_db), current_admin = Depends(get_current_admin_user)):
    return route_crud.delete_stop(db, stop_id)


# ---------- RouteStops ----------
router = APIRouter(prefix="/routes", tags=["Route Management"])

@router.post("/route_stops/", response_model=RouteStopOut)
def create_route_stop(data: RouteStopCreate, db: Session = Depends(get_db), current_admin = Depends(get_current_admin_user)):
    return route_crud.create_route_stop(db, data)

@router.get("/route_stops/", response_model=list[RouteStopOut])
def get_route_stops(db: Session = Depends(get_db)):
    return route_crud.get_all_route_stops(db)


@router.get("/route_stop/search", response_model=List[RouteStopOut])
def search_route_stop_endpoint(
    stop_name: Optional[str] = Query(None, description="Search by stop name"),
    source: Optional[str] = Query(None, description="Search by source"),
    destination: Optional[str] = Query(None, description="Search by destination"),
    db: Session = Depends(get_db),
    current_user: RouteStop = Depends(get_current_admin_user)
):
    route_stop = route_crud.search_route_stop(db, stop_name, source,destination)

    if not route_stop:
        raise HTTPException(status_code=404, detail="No routes and stop found for the given criteria")

    return route_stop


@router.get("/route_stops/{route_stop_id}", response_model=RouteStopOut)
def get_route_stop(route_stop_id: int, db: Session = Depends(get_db)):
    route_stop = route_crud.get_route_stop_by_id(db, route_stop_id)
    if not route_stop:
        raise HTTPException(status_code=404, detail="RouteStop not found")
    return route_stop

@router.get("/route_stops/route/{route_id}", response_model=list[RouteStopOut])
def get_route_stops_by_route(route_id: int, db: Session = Depends(get_db)):
    return route_crud.get_route_stops_by_route(db, route_id)

@router.get("/route_stops/stop/{stop_id}", response_model=list[RouteStopOut])
def get_route_stops_by_stop(stop_id: int, db: Session = Depends(get_db)):
    return route_crud.get_route_stops_by_stop(db, stop_id)

@router.put("/route_stops/{route_stop_id}", response_model=RouteStopOut)
def update_route_stop(route_stop_id: int, data: RouteStopUpdate, db: Session = Depends(get_db), current_admin = Depends(get_current_admin_user)):
    return route_crud.update_route_stop(db, route_stop_id, data)

@router.delete("/route_stops/{route_stop_id}")
def delete_route_stop(route_stop_id: int, db: Session = Depends(get_db), current_admin = Depends(get_current_admin_user)):
    return route_crud.delete_route_stop(db, route_stop_id)
