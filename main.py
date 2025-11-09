
from fastapi import FastAPI
from app.database import Base, engine
from app.api import booking_routes, bus_routes, payment_routes, role_routes, route_routes, schedule_routes, users

app = FastAPI(title="Bus Booking App")


Base.metadata.create_all(bind=engine)


app.include_router(role_routes.router)
app.include_router(users.router)
app.include_router(bus_routes.bustype_router)
app.include_router(bus_routes.layout_router)
app.include_router(bus_routes.bus_router)
app.include_router(bus_routes.seat_router)
app.include_router(bus_routes.busimage_router)
app.include_router(bus_routes.amenity_router)
app.include_router(route_routes.route_router)
app.include_router(route_routes.stop_router)
app.include_router(route_routes.router)
app.include_router(schedule_routes.router)
app.include_router(booking_routes.router)
app.include_router(payment_routes.router)
