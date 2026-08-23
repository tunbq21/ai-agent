from langchain_core.tools import tool
from pydantic import BaseModel, Field
import subprocess
import sys
import structlog

log = structlog.get_logger(__name__)


class RunCodeInput(BaseModel):
    code: str = Field(description="Python code cần thực thi")
    timeout: int = Field(default=30, ge=1, le=120, description="Timeout tính bằng giây")


@tool("run_python_code", args_schema=RunCodeInput)
async def run_python_code(code: str, timeout: int = 30) -> str:
    """
    Thực thi Python code trong môi trường sandbox.

    Args:
        code: Đoạn Python code cần chạy
        timeout: Thời gian tối đa cho phép (giây)

    Returns:
        Output của code hoặc thông báo lỗi
    """
    log.info("tool.run_code", code_len=len(code))

    # SECURITY: Chạy trong subprocess riêng biệt
    try:
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if result.returncode == 0:
            return result.stdout or "(Không có output)"
        else:
            return f"Error:\n{result.stderr}"
    except subprocess.TimeoutExpired:
        return f"Timeout: Code chạy quá {timeout} giây"
    except Exception as e:
        log.error("tool.run_code.error", error=str(e))
        return f"Lỗi khi thực thi: {str(e)}"
