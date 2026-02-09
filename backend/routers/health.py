from datetime import datetime

import httpx
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from config import settings
from database.config import get_db

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """Health check para load balancers y monitoring."""
    # Verificar base de datos
    db_status = "healthy"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "unhealthy"

    # Verificar LLM (compatible con vLLM y Ollama)
    llm_status = "unknown"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            for path in ("/health", "/"):
                try:
                    response = await client.get(f"{settings.VLLM_API_URL}{path}")
                    if response.status_code == 200:
                        llm_status = "healthy"
                        break
                except Exception:
                    continue
            else:
                llm_status = "unhealthy"
    except Exception:
        llm_status = "unavailable"

    overall = "healthy" if db_status == "healthy" else "degraded"

    return {
        "status": overall,
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "timestamp": datetime.utcnow().isoformat(),
        "database": db_status,
        "llm": llm_status,
    }


@router.get("/")
async def root():
    """Informacion basica de la API."""
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": "Asistente fiscal inteligente para Mexico 2026",
        "docs": "/docs",
    }
