import sys
import os

# Ensure backend/ is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from db.database import init_db
from app.api import auth, student, teacher, attendance

app = FastAPI(title="AI Face Attendance System", version="1.0.0")

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(auth.router,       prefix="/api")
app.include_router(student.router,    prefix="/api")
app.include_router(teacher.router,    prefix="/api")
app.include_router(attendance.router, prefix="/api")

# ── Serve Frontend ────────────────────────────────────────────────────────────
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")
PAGES_DIR    = os.path.join(FRONTEND_DIR, "pages")
STATIC_DIR   = os.path.join(FRONTEND_DIR, "static")

if os.path.isdir(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/", include_in_schema=False)
def root():
    return FileResponse(os.path.join(PAGES_DIR, "index.html"))

@app.get("/{page}.html", include_in_schema=False)
def serve_page(page: str):
    path = os.path.join(PAGES_DIR, f"{page}.html")
    if os.path.isfile(path):
        return FileResponse(path)
    return FileResponse(os.path.join(PAGES_DIR, "index.html"))

# ── Startup ───────────────────────────────────────────────────────────────────
@app.on_event("startup")
def startup():
    init_db()
    print("✅  Database initialised")
    print("🚀  Server ready at http://localhost:8000")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
