from fastapi import FastAPI
from app.db import engine, Base
from app.api import routes_doctors, routes_patients, routes_appointments, routes_intake

app = FastAPI(title="Medical Office Assistant API")

# Create tables on startup
@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)

# Include routers
app.include_router(routes_doctors.router)
app.include_router(routes_patients.router)
app.include_router(routes_appointments.router)
app.include_router(routes_intake.router)

@app.get("/")
def root():
    return {"status": "ok"}
