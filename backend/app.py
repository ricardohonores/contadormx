from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database.base import Base
from database.config import engine
from middleware.rate_limit import RateLimitMiddleware
from routers import auth, calendar, calculators, chat, health, wizard


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicializa recursos al arrancar y los libera al cerrar."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Asistente fiscal inteligente para Mexico 2026. "
    "Chatbot RAG, calculadoras fiscales, wizard de negocios "
    "y calendario de obligaciones.",
    lifespan=lifespan,
)

cors_origins = (
    ["*"] if settings.CORS_ORIGINS == "*"
    else [o.strip() for o in settings.CORS_ORIGINS.split(",")]
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    RateLimitMiddleware,
    redis_url=settings.REDIS_URL,
    enabled=settings.RATE_LIMIT_ENABLED,
)

# Routers
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(calculators.router)
app.include_router(chat.router)
app.include_router(wizard.router)
app.include_router(calendar.router)
