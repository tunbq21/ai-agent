from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_community.tools import DuckDuckGoSearchRun
import structlog

log = structlog.get_logger(__name__)


class WebSearchInput(BaseModel):
    query: str = Field(description="Câu truy vấn tìm kiếm web")
    max_results: int = Field(default=3, ge=1, le=10, description="Số kết quả tối đa")


class DocumentSearchInput(BaseModel):
    query: str = Field(description="Câu truy vấn tìm kiếm tài liệu nội bộ")
    top_k: int = Field(default=5, ge=1, le=20, description="Số tài liệu trả về")


@tool("web_search", args_schema=WebSearchInput)
async def web_search(query: str, max_results: int = 3) -> str:
    """
    Tìm kiếm thông tin trên web với DuckDuckGo.

    Args:
        query: Câu truy vấn tìm kiếm
        max_results: Số kết quả tối đa

    Returns:
        Chuỗi kết quả tìm kiếm đã format
    """
    log.info("tool.web_search", query=query)
    try:
        search = DuckDuckGoSearchRun()
        result = search.run(query)
        return result
    except Exception as e:
        log.error("tool.web_search.error", error=str(e))
        return f"Không thể thực hiện tìm kiếm: {str(e)}"


@tool("search_documents", args_schema=DocumentSearchInput)
async def search_documents(query: str, top_k: int = 5) -> str:
    """
    Tìm kiếm tài liệu trong vector store nội bộ.

    Args:
        query: Câu truy vấn tìm kiếm
        top_k: Số tài liệu trả về

    Returns:
        Chuỗi kết quả tìm kiếm đã format với metadata
    """
    log.info("tool.search_documents", query=query, top_k=top_k)
    # TODO: inject retriever từ bên ngoài (dependency injection)
    # Placeholder implementation
    return f"[Kết quả tìm kiếm cho: '{query}' — chưa có vector store được cấu hình]"
