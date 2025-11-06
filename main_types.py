
from datetime import datetime
from enum import Enum
from typing import List
from pydantic import BaseModel

class AppointmentType(str, Enum):
    consultation="General Consultation"
    followup="Follow-up"
    physical="Physical Exam"
    special="Specialist Consultation"

class EventTypeCollection(BaseModel):
    uid: str
    uri: str
    name: str
    duration: float
    description: str
    scheduling_url: str

class AvailableTimeRange(BaseModel):
    start_time: str
    end_time: str

class AvailabilitySlot(BaseModel):
    date: str
    available_slots: List[AvailableTimeRange]

class PatientData(BaseModel):
    name: str
    email: str

class BookingRequest(BaseModel):
    appointment_type: AppointmentType
    patient_data: PatientData

class BookingPaidRequest(BookingRequest):
    start_time: datetime

class BookingResponse(BaseModel):
    booking_url: str