from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from fastapi import Request, HTTPException, status
from app.core.config import SECRET_KEY, SESSION_COOKIE_NAME, SESSION_MAX_AGE

serializer = URLSafeTimedSerializer(SECRET_KEY)


def create_session_token(data: dict) -> str:
    return serializer.dumps(data)


def decode_session_token(token: str) -> dict:
    try:
        return serializer.loads(token, max_age=SESSION_MAX_AGE)
    except SignatureExpired:
        raise HTTPException(status_code=401, detail="Session expired")
    except BadSignature:
        raise HTTPException(status_code=401, detail="Invalid session")


def get_current_user(request: Request) -> dict:
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    return decode_session_token(token)


def require_role(role: str):
    def checker(request: Request) -> dict:
        user = get_current_user(request)
        if user.get("role") != role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access restricted to {role}s only"
            )
        return user
    return checker
