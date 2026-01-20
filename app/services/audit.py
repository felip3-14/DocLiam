import json
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import Appointment, AppointmentAudit


def serialize_appointment(appointment: Appointment) -> dict:
    """Serialize appointment to dict for audit log."""
    if not appointment:
        return None
    
    return {
        "id": appointment.id,
        "doctor_id": appointment.doctor_id,
        "patient_id": appointment.patient_id,
        "start_time": appointment.start_time.isoformat() if appointment.start_time else None,
        "end_time": appointment.end_time.isoformat() if appointment.end_time else None,
        "status": appointment.status.value if appointment.status else None,
        "reminder_job_id": appointment.reminder_job_id
    }


def log_appointment_change(
    db: Session,
    appointment: Appointment,
    action: str,
    actor: str = "system",
    before: Appointment = None
) -> None:
    """Log appointment change to audit table."""
    before_json = json.dumps(serialize_appointment(before)) if before else None
    after_json = json.dumps(serialize_appointment(appointment))
    
    audit = AppointmentAudit(
        appointment_id=appointment.id,
        action=action,
        actor=actor,
        before_json=before_json,
        after_json=after_json,
        created_at=datetime.utcnow()
    )
    
    db.add(audit)
    db.commit()
