from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException
from typing import List, Optional
from datetime import datetime

from app.models.workshop import Workshop, WorkshopStatus
from app.models.registration import Registration, RegistrationStatus
from app.schemas.workshop import WorkshopCreate, WorkshopUpdate

class WorkshopService:
    
    @staticmethod
    def create_workshop(db: Session, workshop_data: WorkshopCreate):
        # Kiểm tra title trùng
        existing = db.query(Workshop).filter(
            Workshop.title == workshop_data.title
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Workshop title already exists")
        
        new_workshop = Workshop(**workshop_data.dict())
        db.add(new_workshop)
        db.commit()
        db.refresh(new_workshop)
        return new_workshop
    
    @staticmethod
    def get_workshops(db: Session, skip: int = 0, limit: int = 100, status: Optional[str] = None):
        query = db.query(Workshop)
        if status:
            query = query.filter(Workshop.status == status)
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def get_workshop(db: Session, workshop_id: int):
        workshop = db.query(Workshop).filter(Workshop.id == workshop_id).first()
        if not workshop:
            raise HTTPException(status_code=404, detail="Workshop not found")
        
        # Đếm số lượng đăng ký hiện tại
        current_count = db.query(func.count(Registration.id)).filter(
            Registration.workshop_id == workshop_id,
            Registration.status == RegistrationStatus.REGISTERED
        ).scalar()
        
        # Convert to dict để thêm current_participants
        workshop_dict = workshop.__dict__
        workshop_dict['current_participants'] = current_count
        return workshop_dict
    
    @staticmethod
    def update_workshop(db: Session, workshop_id: int, workshop_data: WorkshopUpdate):
        workshop = db.query(Workshop).filter(Workshop.id == workshop_id).first()
        if not workshop:
            raise HTTPException(status_code=404, detail="Workshop not found")
        
        update_data = workshop_data.dict(exclude_unset=True)
        
        for key, value in update_data.items():
            setattr(workshop, key, value)
        
        db.commit()
        db.refresh(workshop)
        return workshop
    
    @staticmethod
    def delete_workshop(db: Session, workshop_id: int):
        workshop = db.query(Workshop).filter(Workshop.id == workshop_id).first()
        if not workshop:
            raise HTTPException(status_code=404, detail="Workshop not found")
        
        # Soft delete - chuyển sang cancelled
        workshop.status = WorkshopStatus.CANCELLED
        db.commit()
        return None