from fastapi import APIRouter, Depends, HTTPException, Response, Request
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from db.database import get_db
from app.models.user import User
from app.core.session import (
    create_session_token,
    get_current_user,
    SESSION_COOKIE_NAME,
    SESSION_MAX_AGE,
)

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    user_id: str
    name: str
    email: str
    password: str
    role: str            # "student" | "teacher"
    department: str = ""


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/register")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == req.email).first():
        raise HTTPException(400, "Email already registered.")
    if db.query(User).filter(User.user_id == req.user_id).first():
        raise HTTPException(400, "User ID already taken.")
    if req.role not in ("student", "teacher"):
        raise HTTPException(400, "Role must be 'student' or 'teacher'.")

    user = User(
        user_id=req.user_id,
        name=req.name,
        email=req.email,
        hashed_password=User.hash_password(req.password),
        role=req.role,
        department=req.department,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "Registration successful.", "user_id": user.user_id}


@router.post("/login")
def login(req: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not user.verify_password(req.password):
        raise HTTPException(401, "Invalid email or password.")

    token = create_session_token(
        {"user_id": user.user_id, "name": user.name, "role": user.role, "email": user.email}
    )
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        max_age=SESSION_MAX_AGE,
        samesite="lax",
    )
    return {"message": "Login successful.", "role": user.role, "name": user.name, "face_registered": user.face_registered}


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(SESSION_COOKIE_NAME)
    return {"message": "Logged out."}


@router.get("/me")
def me(request: Request):
    return get_current_user(request)
