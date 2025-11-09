from datetime import datetime
from pydantic import BaseModel

# ---------- Route ----------
class RouteBase(BaseModel):
    source: str
    destination: str
    total_distance: int


class RouteCreate(RouteBase):
    pass


class RouteUpdate(RouteBase):
    pass


class RouteOut(RouteBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ---------- Stop ----------
class StopBase(BaseModel):
    stop_name: str
    region: str


class StopCreate(StopBase):
    pass


class StopUpdate(StopBase):
    pass


class StopOut(StopBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ---------- RouteStop ----------
class RouteStopBase(BaseModel):
    route_id: int
    stop_id: int
    stop_order: int
    distance_from_source: int


class RouteStopCreate(RouteStopBase):
    pass


class RouteStopUpdate(RouteStopBase):
    pass


class RouteStopOut(RouteStopBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
