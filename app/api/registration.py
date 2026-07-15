from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.models import SessionLocal
from app.schemas.registration import RegistrationCreate, RegistrationResponse
from app.schemas.student import StudentResponse
from app.schemas.workshop import WorkshopResponse
from app.services.registration_service import RegistrationService

router = APIRouter(prefix="/registrations", tags=["Registrations"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=RegistrationResponse, status_code=201)
def register_workshop(registration: RegistrationCreate, db: Session = Depends(get_db)):
    return RegistrationService.register_student(db, registration)

@router.delete("/{registration_id}", status_code=204)
def cancel_registration(registration_id: int, db: Session = Depends(get_db)):
    RegistrationService.cancel_registration(db, registration_id)
    return None

@router.get("/students/{student_id}/workshops", response_model=List[WorkshopResponse])
def get_student_workshops(student_id: int, db: Session = Depends(get_db)):
    return RegistrationService.get_student_workshops(db, student_id)

@router.get("/workshops/{workshop_id}/students", response_model=List[StudentResponse])
def get_workshop_students(workshop_id: int, db: Session = Depends(get_db)):
    return RegistrationService.get_workshop_students(db, workshop_id)