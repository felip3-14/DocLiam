from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from app.models import AppointmentStatus


# Doctor schemas
class DoctorCreate(BaseModel):
    name: str
    specialty: str


class DoctorResponse(BaseModel):
    id: int
    name: str
    specialty: str
    
    class Config:
        from_attributes = True


# Patient schemas
class PatientCreate(BaseModel):
    name: str
    phone_e164: str
    whatsapp_e164: Optional[str] = None


class PatientResponse(BaseModel):
    id: int
    name: str
    phone_e164: str
    whatsapp_e164: Optional[str] = None
    
    class Config:
        from_attributes = True


# Appointment schemas
class AppointmentCreate(BaseModel):
    doctor_id: int
    patient_id: int
    start_time: datetime
    end_time: datetime


class AppointmentUpdate(BaseModel):
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: Optional[AppointmentStatus] = None


class AppointmentResponse(BaseModel):
    id: int
    doctor_id: int
    patient_id: int
    start_time: datetime
    end_time: datetime
    status: AppointmentStatus
    reminder_job_id: Optional[str] = None
    
    class Config:
        from_attributes = True


# Intake schemas
class IntakeTokenCreate(BaseModel):
    patient_id: int
    appointment_id: Optional[int] = None


class IntakeTokenResponse(BaseModel):
    token: str
    expires_at: datetime
    
    class Config:
        from_attributes = True


class IntakeSubmit(BaseModel):
    answers: dict


class IntakeSummary(BaseModel):
    chief_complaint: Optional[str] = None
    symptoms: List[str] = Field(default_factory=list)
    duration: Optional[str] = None
    medications: List[str] = Field(default_factory=list)
    allergies: List[str] = Field(default_factory=list)
    red_flags: List[str] = Field(default_factory=list)
    suggested_triage: Optional[str] = None


class IntakeSubmitResponse(BaseModel):
    ok: bool
    summary: IntakeSummary
