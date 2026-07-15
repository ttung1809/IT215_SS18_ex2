from sqlalchemy import Column, Integer, String, Enum, DateTime, func
from app.models import Base
import enum

class StudentStatus(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    student_code = Column(String(20), unique=True, nullable=False, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    status = Column(Enum(StudentStatus), default=StudentStatus.ACTIVE)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())