# AttendAI — AI Face Recognition Attendance System

An anti-proxy, face-verified attendance system. Students register once and can only mark attendance when their own face is detected live by the camera. Proxy punch-ins are rejected with a confidence score.

---

## Project Structure

```
attendance_system/
├── backend/
│   ├── app/
│   │   ├── api/           # Route handlers (auth, student, teacher, attendance)
│   │   ├── core/          # Config, sessions, face utilities
│   │   ├── models/        # SQLAlchemy ORM models
│   │   └── services/      # Business logic (face, attendance)
│   ├── db/                # SQLite DB + connection
│   ├── face_data/         # Stored face encodings (.pkl)
│   │   ├── students/
│   │   └── teachers/
│   ├── main.py            # FastAPI entry point
│   └── requirements.txt
└── frontend/
    ├── pages/             # HTML pages
    └── static/            # CSS + JS
```

---

## Prerequisites

- **Python 3.10+**
- **CMake** and a C++ compiler (required by `dlib` / `face_recognition`)
  - Ubuntu/Debian: `sudo apt-get install cmake build-essential`
  - macOS: `brew install cmake`
  - Windows: Install Visual Studio Build Tools + CMake

---

## Setup & Installation

### 1. Install system dependencies (Linux/macOS)

```bash
# Ubuntu / Debian
sudo apt-get update
sudo apt-get install -y cmake build-essential libopenblas-dev liblapack-dev \
    libx11-dev libgtk-3-dev python3-dev

# macOS
brew install cmake
```

### 2. Create virtual environment

```bash
cd attendance_system/backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
```

### 3. Install Python packages

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

> ⚠️ `face-recognition` installs `dlib` which compiles from source — this may take 5–10 minutes.

### 4. Run the server

```bash
cd attendance_system/backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. Open in browser

```
http://localhost:8000
```

---

## How It Works

### Student Flow
1. **Register** — Create account + capture face photo
2. **Punch In** — Camera captures live face → compared against registered encoding → attendance marked only if confidence ≥ 50%
3. **Punch Out** — Same face verification required
4. **History** — View all past attendance records

### Teacher Flow
1. **Register / Login** — No face requirement (optional)
2. **View Records** — Filter by date, see all students with confidence scores
3. **Override** — Manually mark any record as present/absent

### Anti-Proxy System
- Face encodings are 128-dimensional vectors stored as `.pkl` files
- Every punch-in/out performs a live comparison using Euclidean distance
- Tolerance threshold: `0.50` (configurable in `app/core/config.py`)
- Different face → `403 Forbidden` with confidence score shown

---

## Configuration

Edit `backend/app/core/config.py`:

| Variable | Default | Description |
|---|---|---|
| `FACE_TOLERANCE` | `0.50` | Face match strictness (lower = stricter) |
| `SESSION_MAX_AGE` | `28800` | Session duration in seconds (8h) |

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login + set session cookie |
| POST | `/api/auth/logout` | Clear session |
| GET  | `/api/auth/me` | Get current user |
| POST | `/api/student/register-face` | Save face encoding |
| POST | `/api/student/punch-in` | Face-verified punch-in |
| POST | `/api/student/punch-out` | Face-verified punch-out |
| GET  | `/api/student/history` | Student's attendance history |
| GET  | `/api/student/stats` | Attendance statistics |
| GET  | `/api/student/today` | Today's punch status |
| GET  | `/api/teacher/records` | All records (optionally filtered by date) |
| POST | `/api/teacher/override` | Override attendance status |
| GET  | `/api/teacher/students` | List all students |

Interactive API docs available at: `http://localhost:8000/docs`

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI (Python) |
| Database | SQLite via SQLAlchemy |
| Face AI | `face_recognition` (dlib) |
| Auth | Cookie-based sessions (itsdangerous) |
| Frontend | Vanilla HTML/CSS/JS |
| Passwords | bcrypt (passlib) |

---

## Security Notes

- Passwords are bcrypt-hashed — never stored in plain text
- Sessions are signed with HMAC using a secret key
- Face encodings are stored server-side only — the client only sends raw images
- Tolerance of 0.50 rejects faces that differ by more than 50% from the registered encoding
