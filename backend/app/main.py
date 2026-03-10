import logging
from contextlib import asynccontextmanager
from collections import defaultdict
from time import time

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.core.config import get_settings
from app.core.database import init_db


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

settings = get_settings()

# Simple in-memory rate limiter (use Redis in production)
rate_limit_store: dict = defaultdict(list)
RATE_LIMIT_REQUESTS = 60
RATE_LIMIT_WINDOW = 60  # seconds


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting SehatSaathi AI API...")
    init_db()
    yield
    logger.info("Shutting down SehatSaathi AI API...")


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.debug_mode else None,
    redoc_url="/redoc" if settings.debug_mode else None,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins.split(",") if settings.allowed_origins else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    """Simple rate limiting middleware."""
    client_ip = request.client.host if request.client else "unknown"
    current_time = time()
    
    # Clean old entries
    rate_limit_store[client_ip] = [
        t for t in rate_limit_store[client_ip] if current_time - t < RATE_LIMIT_WINDOW
    ]
    
    if len(rate_limit_store[client_ip]) >= RATE_LIMIT_REQUESTS:
        logger.warning(f"Rate limit exceeded for {client_ip}")
        return JSONResponse(status_code=429, content={"detail": "Too many requests. Please wait."})
    
    rate_limit_store[client_ip].append(current_time)
    response = await call_next(request)
    return response


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests for audit trail."""
    logger.info(f"{request.method} {request.url.path} from {request.client.host if request.client else 'unknown'}")
    response = await call_next(request)
    return response


app.include_router(router, prefix="/api/v1")


@app.get("/")
def root() -> dict:
    return {
        "name": settings.app_name,
        "status": "ok",
        "disclaimer": "Assistive triage only. Not a substitute for licensed medical care.",
    }


@app.get("/health")
def health_check() -> dict:
    """Health check endpoint for load balancers."""
    return {"status": "healthy", "service": settings.app_name}
