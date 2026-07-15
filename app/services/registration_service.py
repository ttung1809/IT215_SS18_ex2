from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from fastapi import HTTPException
from datetime import datetime
from typing import List

from app.models.student import Student, StudentStatus
from app.models.workshop import Workshop, WorkshopStatus
from app.models.registration import Registration, RegistrationStatus
from app.schemas.registration import RegistrationCreate

class RegistrationService:
    
    @staticmethod
    def register_student(db: Session, registration_data: RegistrationCreate):
        # Kiểm tra sinh viên tồn tại và active
        student = db.query(Student).filter(
            Student.id == registration_data.student_id,
            Student.status == StudentStatus.ACTIVE
        ).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found or inactive")
        
        # Kiểm tra workshop tồn tại và hợp lệ
        workshop = db.query(Workshop).filter(
            Workshop.id == registration_data.workshop_id
        ).first()
        if not workshop:
            raise HTTPException(status_code=404, detail="Workshop not found")
        
        # Kiểm tra workshop có thể đăng ký
        if workshop.status not in [WorkshopStatus.UPCOMING, WorkshopStatus.OPEN]:
            raise HTTPException(
                status_code=400, 
                detail=f"Workshop is {workshop.status.value}, cannot register"
            )
        
        # Kiểm tra workshop đã bắt đầu chưa
        if workshop.start_time <= datetime.now():
            raise HTTPException(
                status_code=400, 
                detail="Workshop has already started, registration closed"
            )
        
        # Kiểm tra số lượng hiện tại
        current_count = db.query(func.count(Registration.id)).filter(
            Registration.workshop_id == workshop.id,
            Registration.status == RegistrationStatus.REGISTERED
        ).scalar()
        
        if current_count >= workshop.maximum_participants:
            raise HTTPException(
                status_code=400, 
                detail=f"Workshop is full (max {workshop.maximum_participants} participants)"
            )
        
        # Kiểm tra đã đăng ký chưa
        existing = db.query(Registration).filter(
            Registration.student_id == registration_data.student_id,
            Registration.workshop_id == registration_data.workshop_id,
            Registration.status == RegistrationStatus.REGISTERED
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=400, 
                detail="Student already registered for this workshop"
            )
        
        # Kiểm tra xem có bản ghi cancelled không để tái kích hoạt
        cancelled_reg = db.query(Registration).filter(
            Registration.student_id == registration_data.student_id,
            Registration.workshop_id == registration_data.workshop_id,
            Registration.status == RegistrationStatus.CANCELLED
        ).first()
        
        if cancelled_reg:
            cancelled_reg.status = RegistrationStatus.REGISTERED
            cancelled_reg.updated_at = datetime.now()
            db.commit()
            db.refresh(cancelled_reg)
            return cancelled_reg
        
        # Tạo đăng ký mới
        new_registration = Registration(
            student_id=registration_data.student_id,
            workshop_id=registration_data.workshop_id,
            status=RegistrationStatus.REGISTERED
        )
        
        db.add(new_registration)
        db.commit()
        db.refresh(new_registration)
        return new_registration
    
    @staticmethod
    def cancel_registration(db: Session, registration_id: int):
        registration = db.query(Registration).filter(
            Registration.id == registration_id
        ).first()
        
        if not registration:
            raise HTTPException(status_code=404, detail="Registration not found")
        
        if registration.status == RegistrationStatus.CANCELLED:
            raise HTTPException(status_code=400, detail="Registration already cancelled")
        
        if registration.status == RegistrationStatus.ATTENDED:
            raise HTTPException(status_code=400, detail="Cannot cancel attended registration")
        
        # Kiểm tra workshop đã bắt đầu chưa
        workshop = db.query(Workshop).filter(
            Workshop.id == registration.workshop_id
        ).first()
        
        if workshop and workshop.start_time <= datetime.now():
            raise HTTPException(
                status_code=400, 
                detail="Cannot cancel registration after workshop started"
            )
        
        registration.status = RegistrationStatus.CANCELLED
        registration.updated_at = datetime.now()
        db.commit()
        db.refresh(registration)
        return registration
    
    @staticmethod
    def get_student_workshops(db: Session, student_id: int):
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        registrations = db.query(Registration).filter(
            Registration.student_id == student_id,
            Registration.status == RegistrationStatus.REGISTERED
        ).all()
        
        workshops = []
        for reg in registrations:
            workshop = db.query(Workshop).filter(Workshop.id == reg.workshop_id).first()
            if workshop:
                workshops.append(workshop)
        
        return workshops
    
    @staticmethod
    def get_workshop_students(db: Session, workshop_id: int):
        workshop = db.query(Workshop).filter(Workshop.id == workshop_id).first()
        if not workshop:
            raise HTTPException(status_code=404, detail="Workshop not found")
        
        registrations = db.query(Registration).filter(
            Registration.workshop_id == workshop_id,
            Registration.status == RegistrationStatus.REGISTERED
        ).all()
        
        students = []
        for reg in registrations:
            student = db.query(Student).filter(Student.id == reg.student_id).first()
            if student:
                students.append(student)
        
        return students