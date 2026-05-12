from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from db.database import get_db
from app.core.session import get_current_user
from app.services.attendance_service import get_student_stats, get_student_history

router = APIRouter(prefix="/attendance", tags=["attendance"])


@router.get("/summary")
def summary(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request)
    if user["role"] != "student":
        return {"message": "Summary available for students only."}
    return get_student_stats(db, user["user_id"])
