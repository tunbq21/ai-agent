from typing import Any
from langchain_core.output_parsers import StrOutputParser
from agents.base_agent import BaseAgent
from models.prompt_templates import CHAT_PROMPT, get_current_date
import structlog

log = structlog.get_logger(__name__)

DATA_SYSTEM_PROMPT = """Bạn là chuyên gia phân tích dữ liệu.

Khi phân tích:
- Trình bày kết quả rõ ràng với số liệu cụ thể
- Dùng bảng markdown khi phù hợp
- Nêu insights và khuyến nghị actionable
- Chỉ ra giới hạn của dữ liệu nếu có

Dữ liệu được cung cấp:
{data_context}

Ngày hiện tại: {current_date}
"""


class DataAgent(BaseAgent):
    """
    Data analysis và reporting agent.

    Usage:
        agent = DataAgent()
        response = await agent.run("Phân tích doanh thu Q1", data_context=df_str)
    """

    def _build_chain(self) -> Any:
        from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
        prompt = ChatPromptTemplate.from_messages([
            ("system", DATA_SYSTEM_PROMPT),
            MessagesPlaceholder("messages"),
        ])
        return prompt | self._llm | StrOutputParser()

    async def _invoke(self, user_input: str, **kwargs) -> str:
        data_context = kwargs.get("data_context", "Không có dữ liệu được cung cấp.")
        messages = self._to_messages(user_input)
        response = await self._chain.ainvoke({
            "messages": messages,
            "data_context": data_context,
            "current_date": get_current_date(),
        })
        return response
