import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from loguru import logger

from starlette.middleware.sessions import SessionMiddleware

from core.config import settings
from db.database import engine, Base, check_db_health
from api.routes import auth, sms, numbers, feed, admin
from admin_panel import create_admin

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{line}</cyan> — <level>{message}</level>",
    level="INFO",
    colorize=True,
)
logger.add(
    "logs/fraudguard.log",
    rotation="10 MB",
    retention="30 days",
    compression="zip",
    level="INFO",
    enqueue=True,
)

# ---------------------------------------------------------------------------
# Sentry (optional)
# ---------------------------------------------------------------------------

if settings.SENTRY_DSN:
    import sentry_sdk
    from sentry_sdk.integrations.fastapi import FastApiIntegration
    from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration

    sentry_sdk.init(
        dsn=settings.SENTRY_DSN,
        integrations=[FastApiIntegration(), SqlalchemyIntegration()],
        traces_sample_rate=0.2,
        environment="production",
    )
    logger.info("Sentry error tracking enabled.")

# ---------------------------------------------------------------------------
# Rate limiter
# ---------------------------------------------------------------------------

limiter = Limiter(key_func=get_remote_address)


# ---------------------------------------------------------------------------
# App lifespan
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    import os
    os.makedirs("logs", exist_ok=True)
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables verified / created.")
    yield
    logger.info("Application shutting down.")


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="FraudGuard consumer app API — protects Rwandan mobile money users.",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Session middleware (required for admin panel login)
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

create_admin(app)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(sms.router, prefix="/api/v1")
app.include_router(numbers.router, prefix="/api/v1")
app.include_router(feed.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@app.get("/health", tags=["System"])
async def health():
    from services.cache import is_redis_healthy

    db_ok = check_db_health()
    redis_ok = is_redis_healthy()

    status = "ok" if db_ok else "degraded"
    return {
        "status": status,
        "version": settings.VERSION,
        "checks": {
            "database": "ok" if db_ok else "error",
            "redis": "ok" if redis_ok else ("not_configured" if not settings.REDIS_URL else "error"),
        },
    }
