from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.api.deps import get_db
from app.models import Appointment, AppointmentStatus
from app.schemas import AppointmentCreate, AppointmentUpdate, AppointmentResponse
from app.services.booking import check_conflicts, schedule_reminder
from app.services.audit import log_appointment_change

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.post("", response_model=AppointmentResponse, status_code=201)
def create_appointment(appointment: AppointmentCreate, db: Session = Depends(get_db)):
    """Create a new appointment with conflict checking."""
    check_conflicts(db, appointment.doctor_id, appointment.start_time, appointment.end_time)
    
    db_appointment = Appointment(
        doctor_id=appointment.doctor_id,
        patient_id=appointment.patient_id,
        start_time=appointment.start_time,
        end_time=appointment.end_time,
        status=AppointmentStatus.BOOKED
    )
    db.add(db_appointment)
    db.commit()
    db.refresh(db_appointment)
    
    # Schedule reminder
    schedule_reminder(db, db_appointment)
    
    # Audit log
    log_appointment_change(db, db_appointment, "created", "system")
    
    return db_appointment


@router.get("", response_model=List[AppointmentResponse])
def list_appointments(db: Session = Depends(get_db)):
    """List all appointments."""
    return db.query(Appointment).all()


@router.patch("/{appointment_id}", response_model=AppointmentResponse)
def update_appointment(
    appointment_id: int,
    update: AppointmentUpdate,
    db: Session = Depends(get_db)
):
    """Update appointment times or status."""
    db_appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not db_appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    before = Appointment(
        id=db_appointment.id,
        doctor_id=db_appointment.doctor_id,
        patient_id=db_appointment.patient_id,
        start_time=db_appointment.start_time,
        end_time=db_appointment.end_time,
        status=db_appointment.status,
        reminder_job_id=db_appointment.reminder_job_id
    )
    
    # Check conflicts if times are being updated
    if update.start_time is not None or update.end_time is not None:
        new_start = update.start_time if update.start_time else db_appointment.start_time
        new_end = update.end_time if update.end_time else db_appointment.end_time
        check_conflicts(db, db_appointment.doctor_id, new_start, new_end, exclude_appointment_id=appointment_id)
    
    # Update fields
    if update.start_time is not None:
        db_appointment.start_time = update.start_time
    if update.end_time is not None:
        db_appointment.end_time = update.end_time
    if update.status is not None:
        db_appointment.status = update.status
    
    db.commit()
    db.refresh(db_appointment)
    
    # Audit log
    log_appointment_change(db, db_appointment, "updated", "system", before)
    
    return db_appointment


@router.post("/{appointment_id}/cancel", response_model=AppointmentResponse)
def cancel_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Cancel an appointment."""
    db_appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not db_appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    before = Appointment(
        id=db_appointment.id,
        doctor_id=db_appointment.doctor_id,
        patient_id=db_appointment.patient_id,
        start_time=db_appointment.start_time,
        end_time=db_appointment.end_time,
        status=db_appointment.status,
        reminder_job_id=db_appointment.reminder_job_id
    )
    
    db_appointment.status = AppointmentStatus.CANCELLED
    db.commit()
    db.refresh(db_appointment)
    
    # Audit log
    log_appointment_change(db, db_appointment, "cancelled", "system", before)
    
    return db_appointment
