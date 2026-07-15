from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, List
from app.models.workshop import WorkshopStatus

class WorkshopBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = None
    maximum_participants: int = Field(..., gt=0)
    status: Optional[WorkshopStatus] = WorkshopStatus.UPCOMING
    start_time: datetime
    end_time: Optional[datetime] = None

class WorkshopCreate(WorkshopBase):
    @validator('end_time')
    def validate_end_time(cls, v, values):
        if v and 'start_time' in values:
            if v <= values['start_time']:
                raise ValueError('End time must be after start time')
        return v

class WorkshopUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    description: Optional[str] = None
    maximum_participants: Optional[int] = Field(None, gt=0)
    status: Optional[WorkshopStatus] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

class WorkshopResponse(WorkshopBase):
    id: int
    created_at: datetime
    updated_at: datetime
    current_participants: Optional[int] = 0
    
    class Config:
        from_attributes = True

class WorkshopBriefResponse(BaseModel):
    id: int
    title: str
    status: WorkshopStatus
    start_time: datetime
    maximum_participants: int
    
    class Config:
        from_attributes = True