from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_
from fastapi import HTTPException
from app.models import Appointment, AppointmentStatus
from app.config import settings
from app.rq.queue import get_queue
from app.jobs.reminders import send_appointment_reminder


def check_conflicts(db: Session, doctor_id: int, start_time: datetime, end_time: datetime, exclude_appointment_id: int = None) -> bool:
    """Check if appointment times conflict with existing booked appointments."""
    if end_time <= start_time:
        raise HTTPException(status_code=400, detail="end_time must be after start_time")
    
    query = db.query(Appointment).filter(
        and_(
            Appointment.doctor_id == doctor_id,
            Appointment.status == AppointmentStatus.BOOKED,
            Appointment.start_time < end_time,
            Appointment.end_time > start_time
        )
    )
    
    if exclude_appointment_id:
        query = query.filter(Appointment.id != exclude_appointment_id)
    
    conflicting = query.first()
    if conflicting:
        raise HTTPException(
            status_code=409,
            detail=f"Appointment conflicts with existing appointment {conflicting.id}"
        )
    
    return True


def schedule_reminder(db: Session, appointment: Appointment) -> None:
    """Schedule reminder job for appointment."""
    minutes_before = settings.reminder_default_minutes_before
    run_at = appointment.start_time - timedelta(minutes=minutes_before)
    
    # Don't schedule if run_at is in the past
    if run_at <= datetime.utcnow():
        return
    
    queue = get_queue()
    job = queue.enqueue_at(run_at, send_appointment_reminder, appointment.id)
    
    appointment.reminder_job_id = job.id
    db.commit()
