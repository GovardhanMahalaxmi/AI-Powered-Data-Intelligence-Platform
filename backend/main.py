"""AI-Powered Data Intelligence Platform — FastAPI entrypoint."""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes import router
from backend.core.config import settings

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting AI Data Intelligence Platform | env={settings.APP_ENV}")
    logger.info(f"LLM: {settings.LLM_PROVIDER} | DWH: {settings.ORACLE_ADW_DSN}")
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title="AI-Powered Data Intelligence Platform",
    description=(
        "Enterprise platform bridging Oracle ADW with Generative AI — "
        "Text-to-SQL, AI insights, data quality agents, and anomaly detection. "
        "Built by Govardhan Mahalaxmi — AI Lead & Architect @ Oracle."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "service": "AI-Powered Data Intelligence Platform",
        "capabilities": ["text-to-sql", "ai-insights", "data-quality", "anomaly-detection"],
        "dwh": "Oracle Autonomous Data Warehouse",
        "llm": settings.LLM_PROVIDER,
        "version": "1.0.0",
        "docs": "/docs",
    }
