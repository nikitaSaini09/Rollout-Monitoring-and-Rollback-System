from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import FeatureFlag
from ..schemas import FlagCreate, FlagOut, FlagUpdate
router = APIRouter(prefix="/api/flags", tags=["Feature Flags"])

@router.get("", response_model=list[FlagOut])
def list_flags(db: Session = Depends(get_db)): return db.query(FeatureFlag).order_by(FeatureFlag.id).all()

@router.post("", response_model=FlagOut)
def create_flag(payload: FlagCreate, db: Session = Depends(get_db)):
    if db.query(FeatureFlag).filter_by(name=payload.name).first(): raise HTTPException(409, "Flag name already exists")
    flag = FeatureFlag(**payload.model_dump()); db.add(flag); db.commit(); db.refresh(flag); return flag

@router.patch("/{flag_id}", response_model=FlagOut)
def update_flag(flag_id: int, payload: FlagUpdate, db: Session = Depends(get_db)):
    flag = db.get(FeatureFlag, flag_id)
    if not flag: raise HTTPException(404, "Flag not found")
    for key, value in payload.model_dump(exclude_unset=True).items(): setattr(flag, key, value)
    db.commit(); db.refresh(flag); return flag

@router.post("/{flag_id}/toggle", response_model=FlagOut)
def toggle_flag(flag_id: int, db: Session = Depends(get_db)):
    flag = db.get(FeatureFlag, flag_id)
    if not flag: raise HTTPException(404, "Flag not found")
    flag.is_enabled = not flag.is_enabled
    if flag.is_enabled and flag.rollout_percentage == 0: flag.rollout_percentage = 10
    db.commit(); db.refresh(flag); return flag

@router.delete("/{flag_id}")
def delete_flag(flag_id: int, db: Session = Depends(get_db)):
    flag = db.get(FeatureFlag, flag_id)
    if not flag: raise HTTPException(404, "Flag not found")
    db.delete(flag); db.commit(); return {"ok": True}
