"""
FastAPI microservice for AI Career Recommendation & Resume Analysis.
Loads the SentenceTransformer embedding model and calibrated classifier on startup,
automatically training the model if models/career_classifier.joblib is missing.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import List, Optional

import joblib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sentence_transformers import SentenceTransformer

from analyzer import ResumeAnalyzer
from train_model import CLASSIFIER_PATH, EMBEDDING_MODEL_NAME, train_and_save


class AnalyzeRequest(BaseModel):
    resume_text: str = Field(..., min_length=20, description="Extracted plain text from resume")
    file_name: Optional[str] = Field(default=None, description="Original uploaded file name")


class CareerPrediction(BaseModel):
    category: str
    confidence: float
    roles: List[str]


class AnalyzeResponse(BaseModel):
    top_careers: List[CareerPrediction]
    extracted_skills: List[str]
    missing_skills: List[str]
    resume_score: int
    suggestions: List[str]


class AppState:
    analyzer: Optional[ResumeAnalyzer] = None
    model_loaded: bool = False


state = AppState()


@asynccontextmanager
async def lifespan(_: FastAPI):
    if not CLASSIFIER_PATH.exists():
        print("Classifier artifact not found. Running train_model.py automatically...")
        train_and_save()

    classifier = joblib.load(CLASSIFIER_PATH)
    embedder = SentenceTransformer(EMBEDDING_MODEL_NAME)
    state.analyzer = ResumeAnalyzer(classifier=classifier, embedder=embedder)
    state.model_loaded = True
    print("ML Career Recommendation service is ready.")
    yield
    state.analyzer = None
    state.model_loaded = False


app = FastAPI(
    title="AI Career Recommendation ML Service",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
def health_check():
    return {"status": "ok", "model_loaded": state.model_loaded}


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze_resume(payload: AnalyzeRequest):
    if not state.model_loaded or state.analyzer is None:
        raise HTTPException(status_code=503, detail="ML model is not loaded yet.")

    cleaned = payload.resume_text.strip()
    if len(cleaned) < 20:
        raise HTTPException(status_code=400, detail="Resume text is too short for analysis.")

    result = state.analyzer.analyze(cleaned)
    return AnalyzeResponse(**result)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)
