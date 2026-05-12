from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional
from db.database import get_db
from app.core.session import require_role
from app.models.user import User
from app.services.face_service import save_face_encoding
from app.services.attendance_service import get_all_records, teacher_override

router = APIRouter(prefix="/teacher", tags=["teacher"])
require_teacher = require_role("teacher")


class FaceImageRequest(BaseModel):
    image: str


class OverrideRequest(BaseModel):
    record_id: int
    status: str   # "present" | "absent"


@router.post("/register-face")
def register_face(
    req: FaceImageRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_teacher),
):
    user_id = current_user["user_id"]
    try:
        save_face_encoding(user_id, "teacher", req.image)
    except ValueError as e:
        raise HTTPException(400, str(e))

    user = db.query(User).filter(User.user_id == user_id).first()
    user.face_registered = True
    db.commit()
    return {"message": "Face registered successfully."}


@router.get("/records")
def all_records(
    request: Request,
    date: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_teacher),
):
    records = get_all_records(db, date_filter=date)
    return [
        {
            "id": r.id,
            "student_id": r.student_id,
            "student_name": r.student_name,
            "date": r.date,
            "punch_in": r.punch_in.isoformat() if r.punch_in else None,
            "punch_out": r.punch_out.isoformat() if r.punch_out else None,
            "punch_in_confidence": r.punch_in_confidence,
            "punch_out_confidence": r.punch_out_confidence,
            "status": r.status,
            "marked_by": r.marked_by,
        }
        for r in records
    ]


@router.post("/override")
def override_attendance(
    req: OverrideRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_teacher),
):
    if req.status not in ("present", "absent"):
        raise HTTPException(400, "Status must be 'present' or 'absent'.")
    try:
        record = teacher_override(db, req.record_id, req.status, current_user["user_id"])
    except ValueError as e:
        raise HTTPException(404, str(e))
    return {"message": f"Record updated to '{req.status}'.", "id": record.id}


@router.get("/students")
def list_students(
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_teacher),
):
    students = db.query(User).filter(User.role == "student").all()
    return [
        {
            "user_id": s.user_id,
            "name": s.name,
            "email": s.email,
            "department": s.department,
            "face_registered": s.face_registered,
        }
        for s in students
    ]
