"""
Main FastAPI application entry point.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

logger = logging.getLogger(__name__)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

import app.models  # noqa: F401 — registers all models with Base.metadata
from app.core.config import settings
from app.db.base import Base, engine
from app.services.gemini_chat_service import chat_gemini


def _warm_sentence_model() -> None:
    """Load the sentence-transformer model in the background at startup."""
    try:
        from app.nlp.similarity import _get_sentence_model

        _get_sentence_model()
        logger.info("Sentence-transformer model warmed up")
    except Exception as exc:
        logger.warning("Sentence-transformer warm-up failed: %s", exc)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create any missing tables on startup (idempotent, safe with Alembic)
    Base.metadata.create_all(bind=engine)
    # Pre-load the sentence-transformer so the first analysis request is fast
    import threading

    threading.Thread(target=_warm_sentence_model, daemon=True).start()
    yield


# Create FastAPI application
app = FastAPI(
    lifespan=lifespan,
    title=settings.PROJECT_NAME,
    version=settings.APP_VERSION,
    description="AI-powered pharmaceutical similarity detection platform",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)


@app.get("/")
async def root():
    return {
        "message": "PharmaGuard AI API",
        "version": settings.APP_VERSION,
        "status": "operational",
    }


@app.get("/health")
async def health_check():
    db_status = "connected"
    try:
        from app.db.base import SessionLocal

        db = SessionLocal()
        db.execute(__import__("sqlalchemy").text("SELECT 1"))
        db.close()
    except Exception as exc:
        db_status = f"error: {exc}"
    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "environment": settings.ENVIRONMENT,
        "database": db_status,
    }


@app.post("/analyze")
async def analyze(prompt: str):
    """Legacy Gemini analyze endpoint."""
    if not settings.GEMINI_API_KEY:
        raise HTTPException(status_code=503, detail="GEMINI_API_KEY is not configured")

    try:
        result = chat_gemini(
            [{"role": "user", "content": prompt}],
            "You are a pharmaceutical analysis assistant.",
        )
        return {"status": "success", "result": result}
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": str(e)},
        )


# Include API routers
from app.api.v1.router import api_router

app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX,
)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.RELOAD,
        workers=settings.WORKERS,
    )
