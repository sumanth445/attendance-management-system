import os
import secrets

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SECRET_KEY = os.getenv("SECRET_KEY", secrets.token_hex(32))
SESSION_COOKIE_NAME = "attendance_session"
SESSION_MAX_AGE = 60 * 60 * 8  # 8 hours

FACE_DATA_DIR = os.path.join(BASE_DIR, "face_data")
STUDENTS_FACE_DIR = os.path.join(FACE_DATA_DIR, "students")
TEACHERS_FACE_DIR = os.path.join(FACE_DATA_DIR, "teachers")

FACE_TOLERANCE = 0.50   # Lower = stricter match
MIN_FACE_CONFIDENCE = 0.6

os.makedirs(STUDENTS_FACE_DIR, exist_ok=True)
os.makedirs(TEACHERS_FACE_DIR, exist_ok=True)
