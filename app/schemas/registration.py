from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from app.models.registration import RegistrationStatus
from app.schemas.student import StudentBriefResponse
from app.schemas.workshop import WorkshopBriefResponse

class RegistrationCreate(BaseModel):
    student_id: int
    workshop_id: int

class RegistrationResponse(BaseModel):
    id: int
    student_id: int
    workshop_id: int
    status: RegistrationStatus
    registered_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class RegistrationDetailResponse(RegistrationResponse):
    student: StudentBriefResponse
    workshop: WorkshopBriefResponse