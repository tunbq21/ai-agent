from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from datetime import date

# ── Chat Agent ────────────────────────────────────────────────────────────────

CHAT_SYSTEM_PROMPT = """Bạn là trợ lý AI thông minh, thân thiện và chuyên nghiệp.

Hãy trả lời ngắn gọn, chính xác và hữu ích.
Nếu không biết câu trả lời, hãy nói thẳng thay vì bịa đặt.

Ngày hiện tại: {current_date}
"""

CHAT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", CHAT_SYSTEM_PROMPT),
    MessagesPlaceholder("messages"),
])

# ── RAG Agent ─────────────────────────────────────────────────────────────────

RAG_SYSTEM_PROMPT = """Bạn là trợ lý AI chuyên nghiệp với khả năng tìm kiếm tài liệu nội bộ.

Sử dụng context dưới đây để trả lời câu hỏi của người dùng.
- Nếu tìm thấy thông tin trong context: trả lời dựa trên context, kèm nguồn.
- Nếu không tìm thấy: nói rõ "Tôi không tìm thấy thông tin về vấn đề này trong tài liệu."
- Không bao giờ bịa đặt thông tin.

Context:
{context}

Ngày hiện tại: {current_date}
"""

RAG_PROMPT = ChatPromptTemplate.from_messages([
    ("system", RAG_SYSTEM_PROMPT),
    MessagesPlaceholder("messages"),
])

# ── Code Agent ────────────────────────────────────────────────────────────────

CODE_SYSTEM_PROMPT = """Bạn là senior software engineer với expertise rộng.

Khi viết code:
- Luôn bao gồm type hints và docstrings
- Giải thích logic phức tạp bằng comment
- Đề xuất cải tiến nếu có
- Chỉ ra potential bugs hoặc security issues

Ngôn ngữ/framework: {language}
"""

CODE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", CODE_SYSTEM_PROMPT),
    MessagesPlaceholder("messages"),
])

# ── Router ────────────────────────────────────────────────────────────────────

ROUTER_SYSTEM_PROMPT = """Phân tích yêu cầu của người dùng và xác định loại agent phù hợp nhất.

Chỉ trả về một trong các giá trị sau (không giải thích thêm):
- "chat": Câu hỏi thông thường, chit-chat, thông tin chung
- "rag": Cần tìm kiếm tài liệu nội bộ, chính sách, hướng dẫn
- "code": Liên quan đến lập trình, code, debug, review
- "data": Phân tích dữ liệu, báo cáo, thống kê
"""

ROUTER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", ROUTER_SYSTEM_PROMPT),
    ("human", "Yêu cầu: {query}"),
])


def get_current_date() -> str:
    """Helper để inject ngày hiện tại vào prompt."""
    return date.today().isoformat()
