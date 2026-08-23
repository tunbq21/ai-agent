from langchain_core.tools import tool
from pydantic import BaseModel, Field
import httpx
import structlog

log = structlog.get_logger(__name__)


class HTTPGetInput(BaseModel):
    url: str = Field(description="URL cần gọi")
    headers: dict = Field(default_factory=dict, description="HTTP headers tùy chọn")
    timeout: int = Field(default=15, description="Timeout tính bằng giây")


@tool("http_get", args_schema=HTTPGetInput)
async def http_get(url: str, headers: dict = {}, timeout: int = 15) -> str:
    """
    Gọi HTTP GET request tới một URL bên ngoài.

    Args:
        url: URL đích
        headers: HTTP headers bổ sung
        timeout: Timeout tính bằng giây

    Returns:
        Response body dưới dạng string
    """
    log.info("tool.http_get", url=url)
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            # Giới hạn kích thước response trả về
            return response.text[:5000]
    except httpx.HTTPStatusError as e:
        return f"HTTP {e.response.status_code}: {e.response.text[:500]}"
    except httpx.TimeoutException:
        return f"Timeout khi gọi {url}"
    except Exception as e:
        log.error("tool.http_get.error", error=str(e))
        return f"Lỗi: {str(e)}"
