from pydantic import BaseModel, EmailStr, Field, validator
from datetime import datetime
from typing import Optional
from app.models.student import StudentStatus

class StudentBase(BaseModel):
    student_code: str = Field(..., min_length=5, max_length=20)
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    status: Optional[StudentStatus] = StudentStatus.ACTIVE

class StudentCreate(StudentBase):
    pass

class StudentUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[EmailStr] = None
    status: Optional[StudentStatus] = None

class StudentResponse(StudentBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class StudentBriefResponse(BaseModel):
    id: int
    student_code: str
    full_name: str
    email: str
    
    class Config:
        from_attributes = True