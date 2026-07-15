from sqlalchemy import Column, Integer, ForeignKey, Enum, DateTime, func, UniqueConstraint
from sqlalchemy.orm import relationship
from app.models import Base
import enum

class RegistrationStatus(enum.Enum):
    REGISTERED = "registered"
    CANCELLED = "cancelled"
    ATTENDED = "attended"

class Registration(Base):
    __tablename__ = "registrations"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    workshop_id = Column(Integer, ForeignKey("workshops.id", ondelete="CASCADE"), nullable=False)
    status = Column(Enum(RegistrationStatus), default=RegistrationStatus.REGISTERED)
    registered_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Quan hệ
    student = relationship("Student", backref="registrations")
    workshop = relationship("Workshop", backref="registrations")
    
    __table_args__ = (
        UniqueConstraint('student_id', 'workshop_id', 'status', name='unique_registration'),
    )