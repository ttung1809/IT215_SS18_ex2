from sqlalchemy.orm import Session
from fastapi import HTTPException
from typing import List, Optional

from app.models.student import Student, StudentStatus
from app.schemas.student import StudentCreate, StudentUpdate

class StudentService:
    
    @staticmethod
    def create_student(db: Session, student_data: StudentCreate):
        # Kiểm tra student_code đã tồn tại
        existing = db.query(Student).filter(
            Student.student_code == student_data.student_code
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Student code already exists")
        
        # Kiểm tra email đã tồn tại
        existing_email = db.query(Student).filter(
            Student.email == student_data.email
        ).first()
        if existing_email:
            raise HTTPException(status_code=400, detail="Email already exists")
        
        new_student = Student(**student_data.dict())
        db.add(new_student)
        db.commit()
        db.refresh(new_student)
        return new_student
    
    @staticmethod
    def get_students(db: Session, skip: int = 0, limit: int = 100):
        return db.query(Student).filter(
            Student.status == StudentStatus.ACTIVE
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_student(db: Session, student_id: int):
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        return student
    
    @staticmethod
    def update_student(db: Session, student_id: int, student_data: StudentUpdate):
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        update_data = student_data.dict(exclude_unset=True)
        
        # Kiểm tra email mới không bị trùng
        if 'email' in update_data:
            existing = db.query(Student).filter(
                Student.email == update_data['email'],
                Student.id != student_id
            ).first()
            if existing:
                raise HTTPException(status_code=400, detail="Email already exists")
        
        for key, value in update_data.items():
            setattr(student, key, value)
        
        db.commit()
        db.refresh(student)
        return student
    
    @staticmethod
    def delete_student(db: Session, student_id: int):
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Soft delete
        student.status = StudentStatus.INACTIVE
        db.commit()
        return None