from abc import ABC, abstractmethod
from typing import Any
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage, HumanMessage
from models.llm_factory import get_llm
import structlog

log = structlog.get_logger(__name__)


class BaseAgent(ABC):
    """
    Base class chung cho tất cả agents trong hệ thống.

    Mọi agent cụ thể đều phải kế thừa class này và implement `_build_chain`.
    """

    def __init__(
        self,
        provider: str = "openai",
        model: str | None = None,
        temperature: float | None = None,
    ) -> None:
        self._llm: BaseChatModel = get_llm(
            provider=provider,
            model=model,
            temperature=temperature,
        )
        self._chain = self._build_chain()

    @abstractmethod
    def _build_chain(self) -> Any:
        """Xây dựng LangChain chain cho agent này."""
        ...

    async def run(self, user_input: str, **kwargs) -> str:
        """
        Chạy agent với user input.

        Args:
            user_input: Câu hỏi / lệnh từ người dùng
            **kwargs: Các tham số bổ sung (session_id, context, v.v.)

        Returns:
            Chuỗi response từ agent

        Raises:
            ValueError: Nếu user_input rỗng
        """
        if not user_input or not user_input.strip():
            raise ValueError("Input không được rỗng")

        log.info("agent.run.start", agent=self.__class__.__name__, input_len=len(user_input))

        try:
            result = await self._invoke(user_input, **kwargs)
            log.info("agent.run.done", agent=self.__class__.__name__)
            return result
        except Exception as e:
            log.error("agent.run.error", agent=self.__class__.__name__, error=str(e))
            raise

    @abstractmethod
    async def _invoke(self, user_input: str, **kwargs) -> str:
        """Thực thi logic cụ thể của từng agent."""
        ...

    def _to_messages(self, user_input: str) -> list[BaseMessage]:
        """Chuyển string input thành list messages."""
        return [HumanMessage(content=user_input)]
