import os

from dotenv import load_dotenv

load_dotenv()  # must run before any other module reads env vars

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from ai_engine import analyze_chart, AnalysisError
from utils import validate_image, check_size, InvalidImageError

MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "8"))
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]

app = FastAPI(title="STR AI Coach API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    """Simple health check so the frontend (or you) can confirm the API is up."""
    return {"status": "ok"}


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    image_bytes = await file.read()

    try:
        check_size(image_bytes, MAX_UPLOAD_MB)
        mime_type = validate_image(image_bytes, file.content_type)
    except InvalidImageError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        result = analyze_chart(image_bytes, mime_type)
    except AnalysisError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except RuntimeError as e:
        # e.g. missing API key
        raise HTTPException(status_code=500, detail=str(e))

    return {"analysis": result}
