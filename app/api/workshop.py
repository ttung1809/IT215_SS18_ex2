from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models import SessionLocal
from app.schemas.workshop import WorkshopCreate, WorkshopResponse, WorkshopUpdate
from app.services.workshop_service import WorkshopService

router = APIRouter(prefix="/workshops", tags=["Workshops"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=WorkshopResponse, status_code=201)
def create_workshop(workshop: WorkshopCreate, db: Session = Depends(get_db)):
    return WorkshopService.create_workshop(db, workshop)

@router.get("/", response_model=List[WorkshopResponse])
def get_workshops(
    skip: int = 0, 
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return WorkshopService.get_workshops(db, skip, limit, status)

@router.get("/{workshop_id}", response_model=WorkshopResponse)
def get_workshop(workshop_id: int, db: Session = Depends(get_db)):
    return WorkshopService.get_workshop(db, workshop_id)

@router.put("/{workshop_id}", response_model=WorkshopResponse)
def update_workshop(workshop_id: int, workshop: WorkshopUpdate, db: Session = Depends(get_db)):
    return WorkshopService.update_workshop(db, workshop_id, workshop)

@router.delete("/{workshop_id}", status_code=204)
def delete_workshop(workshop_id: int, db: Session = Depends(get_db)):
    WorkshopService.delete_workshop(db, workshop_id)
    return None