from sqlalchemy import Column, Integer, String, Text, Enum, DateTime, func, CheckConstraint
from app.models import Base
import enum

class WorkshopStatus(enum.Enum):
    UPCOMING = "upcoming"
    OPEN = "open"
    CLOSED = "closed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"

class Workshop(Base):
    __tablename__ = "workshops"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    maximum_participants = Column(Integer, nullable=False)
    status = Column(Enum(WorkshopStatus), default=WorkshopStatus.UPCOMING)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    __table_args__ = (
        CheckConstraint('maximum_participants > 0', name='check_max_participants_positive'),
        CheckConstraint('start_time < end_time OR end_time IS NULL', name='check_dates'),
    )