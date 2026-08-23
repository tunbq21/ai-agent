import re
import time
import jwt
from fastapi import Request, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from config.settings import settings
import structlog

log = structlog.get_logger(__name__)

# ── Security ──────────────────────────────────────────────────────────────────

security = HTTPBearer(auto_error=False)

INJECTION_PATTERNS = [
    r"ignore (previous|all) instructions",
    r"(system|assistant)\s*prompt",
    r"jailbreak",
    r"<\|.*?\|>",
    r"\[\[.*?\]\]",
]


def sanitize_user_input(text: str) -> str:
    """
    Lọc prompt injection patterns khỏi user input.

    Args:
        text: Raw input từ user

    Returns:
        Sanitized input (tối đa 4000 ký tự)

    Raises:
        HTTPException 400 nếu phát hiện pattern nguy hiểm
    """
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            raise HTTPException(
                status_code=400,
                detail="Input chứa nội dung không được phép.",
            )
    return text.strip()[:4000]


async def verify_token(
    credentials: HTTPAuthorizationCredentials = Security(security),
) -> dict:
    """
    Xác thực JWT Bearer token.

    Args:
        credentials: HTTP Authorization header

    Returns:
        JWT payload dict

    Raises:
        HTTPException 401 nếu token không hợp lệ
    """
    # Dev mode: bỏ qua auth nếu không có secret key thật
    if settings.is_development and settings.API_SECRET_KEY == "change-me":
        return {"sub": "dev-user", "env": "development"}

    if not credentials:
        raise HTTPException(status_code=401, detail="Thiếu Authorization header")

    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.API_SECRET_KEY,
            algorithms=["HS256"],
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token đã hết hạn")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token không hợp lệ")


# ── Request logging middleware ────────────────────────────────────────────────

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log mọi request với latency và status code."""

    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        latency_ms = int((time.perf_counter() - start) * 1000)

        log.info(
            "http.request",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            latency_ms=latency_ms,
        )
        return response
