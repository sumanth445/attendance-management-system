from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from db.database import get_db
from app.core.session import require_role
from app.models.user import User
from app.services.face_service import save_face_encoding, verify_face
from app.services.attendance_service import (
    punch_in,
    punch_out,
    get_student_history,
    get_student_stats,
    get_today_record,
)

router = APIRouter(prefix="/student", tags=["student"])
require_student = require_role("student")


class FaceImageRequest(BaseModel):
    image: str   # base64 data URL


@router.post("/register-face")
def register_face(
    req: FaceImageRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_student),
):
    user_id = current_user["user_id"]
    try:
        save_face_encoding(user_id, "student", req.image)
    except ValueError as e:
        raise HTTPException(400, str(e))

    user = db.query(User).filter(User.user_id == user_id).first()
    user.face_registered = True
    db.commit()
    return {"message": "Face registered successfully."}


@router.post("/punch-in")
def student_punch_in(
    req: FaceImageRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_student),
):
    user_id = current_user["user_id"]
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user.face_registered:
        raise HTTPException(400, "Face not registered. Please register your face first.")

    try:
        is_match, confidence = verify_face(user_id, "student", req.image)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except FileNotFoundError:
        raise HTTPException(400, "No registered face found. Please register your face.")

    if not is_match:
        raise HTTPException(
            403,
            f"Face verification failed (confidence: {confidence:.0%}). Proxy attendance not allowed."
        )

    try:
        record = punch_in(db, user_id, user.name, confidence)
    except ValueError as e:
        raise HTTPException(400, str(e))

    return {
        "message": "Punch-in successful.",
        "time": record.punch_in.isoformat(),
        "confidence": f"{confidence:.0%}",
    }


@router.post("/punch-out")
def student_punch_out(
    req: FaceImageRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_student),
):
    user_id = current_user["user_id"]
    user = db.query(User).filter(User.user_id == user_id).first()

    try:
        is_match, confidence = verify_face(user_id, "student", req.image)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except FileNotFoundError:
        raise HTTPException(400, "No registered face found.")

    if not is_match:
        raise HTTPException(
            403,
            f"Face verification failed (confidence: {confidence:.0%}). Proxy attendance not allowed."
        )

    try:
        record = punch_out(db, user_id, confidence)
    except ValueError as e:
        raise HTTPException(400, str(e))

    duration = None
    if record.punch_in and record.punch_out:
        delta = record.punch_out - record.punch_in
        hours, rem = divmod(int(delta.total_seconds()), 3600)
        minutes = rem // 60
        duration = f"{hours}h {minutes}m"

    return {
        "message": "Punch-out successful.",
        "time": record.punch_out.isoformat(),
        "confidence": f"{confidence:.0%}",
        "duration": duration,
    }


@router.get("/history")
def student_history(
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_student),
):
    user_id = current_user["user_id"]
    records = get_student_history(db, user_id)
    return [
        {
            "id": r.id,
            "date": r.date,
            "punch_in": r.punch_in.isoformat() if r.punch_in else None,
            "punch_out": r.punch_out.isoformat() if r.punch_out else None,
            "status": r.status,
        }
        for r in records
    ]


@router.get("/stats")
def student_stats(
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_student),
):
    return get_student_stats(db, current_user["user_id"])


@router.get("/today")
def today_status(
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_student),
):
    record = get_today_record(db, current_user["user_id"])
    if not record:
        return {"status": "not_started", "punch_in": None, "punch_out": None}
    return {
        "status": record.status,
        "punch_in": record.punch_in.isoformat() if record.punch_in else None,
        "punch_out": record.punch_out.isoformat() if record.punch_out else None,
    }
