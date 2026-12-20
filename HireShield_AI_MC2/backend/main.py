from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from routes.analyze import router as analyze_router
from routes.upload import router as upload_router

app = FastAPI(title="HireShield AI - MC2", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=False,
    allow_methods=["*"], allow_headers=["*"],
)
app.include_router(analyze_router, prefix="/api")
app.include_router(upload_router, prefix="/api")

@app.get("/api/health")
def health():
    return {"status": "ok", "project": "HireShield AI", "milestone": "MC-2"}

frontend = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/", StaticFiles(directory=frontend, html=True), name="frontend")
