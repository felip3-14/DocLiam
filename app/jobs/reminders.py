from sqlalchemy.orm import Session
from app.db import SessionLocal
from app.models import Appointment
from app.services.messaging.twilio_provider import get_messaging_provider


def send_appointment_reminder(appointment_id: int) -> None:
    """Send reminder for appointment. Creates its own DB session."""
    db = SessionLocal()
    try:
        appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
        if not appointment:
            return
        
        if appointment.status.value != "booked":
            return
        
        # Format message
        start_time_str = appointment.start_time.strftime("%Y-%m-%d %H:%M")
        message = f"Reminder: You have an appointment with Dr. {appointment.doctor.name} on {start_time_str}"
        
        # Send via preferred channel (WhatsApp if available, else SMS)
        provider = get_messaging_provider()
        if appointment.patient.whatsapp_e164:
            provider.send_whatsapp(appointment.patient.whatsapp_e164, message)
        else:
            provider.send_sms(appointment.patient.phone_e164, message)
    finally:
        db.close()
