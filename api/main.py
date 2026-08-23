from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config.settings import settings
from config.logging_config import setup_logging
from api.middleware import RequestLoggingMiddleware
from api.routes import chat, agent, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup và shutdown logic."""
    setup_logging()
    yield
    # Cleanup nếu cần (đóng DB connections, v.v.)


app = FastAPI(
    title="AI Agent API",
    description="Production-grade AI Agent system powered by LangChain & LangGraph",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs" if not settings.is_production else None,
    redoc_url="/redoc" if not settings.is_production else None,
)

# ── Middleware ─────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(RequestLoggingMiddleware)

# ── Routers ────────────────────────────────────────────────────────────────────

app.include_router(health.router)
app.include_router(chat.router)
app.include_router(agent.router)

# ── Global error handler ───────────────────────────────────────────────────────

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": str(exc) if not settings.is_production else "Lỗi hệ thống. Vui lòng thử lại sau.",
            }
        },
    )
