from langchain_core.tools import tool
from pydantic import BaseModel, Field
import structlog

log = structlog.get_logger(__name__)


class ReadCSVInput(BaseModel):
    file_path: str = Field(description="Đường dẫn tới file CSV")
    max_rows: int = Field(default=100, description="Số hàng tối đa đọc vào")


class SQLQueryInput(BaseModel):
    query: str = Field(description="SQL query cần thực thi")
    database_url: str = Field(default="", description="Database URL (tùy chọn)")


@tool("read_csv", args_schema=ReadCSVInput)
async def read_csv(file_path: str, max_rows: int = 100) -> str:
    """
    Đọc file CSV và trả về dữ liệu dạng markdown table.

    Args:
        file_path: Đường dẫn tới file CSV
        max_rows: Số hàng tối đa

    Returns:
        Dữ liệu CSV dạng markdown table
    """
    log.info("tool.read_csv", file_path=file_path)
    try:
        import csv
        rows = []
        with open(file_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames or []
            for i, row in enumerate(reader):
                if i >= max_rows:
                    break
                rows.append(row)

        if not rows:
            return "File CSV rỗng."

        # Format as markdown table
        header_row = " | ".join(headers)
        separator = " | ".join(["---"] * len(headers))
        data_rows = "\n".join(
            " | ".join(str(row.get(h, "")) for h in headers)
            for row in rows
        )
        return f"| {header_row} |\n| {separator} |\n" + "\n".join(
            f"| {' | '.join(str(row.get(h, '')) for h in headers)} |"
            for row in rows
        )
    except FileNotFoundError:
        return f"Không tìm thấy file: {file_path}"
    except Exception as e:
        log.error("tool.read_csv.error", error=str(e))
        return f"Lỗi khi đọc CSV: {str(e)}"


@tool("sql_query", args_schema=SQLQueryInput)
async def sql_query(query: str, database_url: str = "") -> str:
    """
    Thực thi SQL query và trả về kết quả.

    Args:
        query: SQL query
        database_url: Database URL (nếu không có dùng từ settings)

    Returns:
        Kết quả query dạng string
    """
    from config.settings import settings
    db_url = database_url or settings.DATABASE_URL
    log.info("tool.sql_query", query_preview=query[:100])
    # TODO: implement với SQLAlchemy
    return f"[SQL Query Tool] Query: {query[:200]}... (chưa implement)"
