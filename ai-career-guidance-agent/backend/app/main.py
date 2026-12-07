import io
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pypdf import PdfReader

from app.core.config import settings
from app.models.schemas import (
    CareerAnalysisRequest,
    CareerAnalysisResponse,
    CoachChatRequest,
    CoachChatResponse,
)
from app.agents.pipeline import orchestrator

app = FastAPI(title=settings.PROJECT_NAME, version=settings.VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"


@app.get("/api/health")
def health_check():
    return {
        "status": "online",
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "gemini_configured": settings.has_valid_api_key,
        "primary_model": settings.PRIMARY_MODEL,
    }


@app.post("/api/analyze", response_model=CareerAnalysisResponse)
def analyze_career(payload: CareerAnalysisRequest):
    return orchestrator.run_pipeline(payload)


@app.post("/api/coach/chat", response_model=CoachChatResponse)
def coach_chat(payload: CoachChatRequest):
    return orchestrator.run_coach_chat(payload)


@app.post("/api/parse-resume")
async def parse_resume_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    content = await file.read()
    try:
        reader = PdfReader(io.BytesIO(content))
        extracted = []
        for page in reader.pages[:5]:
            text = page.extract_text() or ""
            extracted.append(text.strip())
        full_text = "\n".join(extracted).strip()
        return {"filename": file.filename, "extracted_text": full_text[:4500]}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to parse PDF: {exc}")


if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/")
    def serve_index():
        return FileResponse(str(FRONTEND_DIR / "index.html"))
