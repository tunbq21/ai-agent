from typing import Any
from langchain_core.output_parsers import StrOutputParser
from agents.base_agent import BaseAgent
from models.prompt_templates import CODE_PROMPT
import structlog

log = structlog.get_logger(__name__)


class CodeAgent(BaseAgent):
    """
    Code generation, review, và debug agent.

    Usage:
        agent = CodeAgent(language="Python")
        response = await agent.run("Viết hàm tính fibonacci")
    """

    def __init__(self, language: str = "Python", **kwargs) -> None:
        self._language = language
        super().__init__(**kwargs)

    def _build_chain(self) -> Any:
        return CODE_PROMPT | self._llm | StrOutputParser()

    async def _invoke(self, user_input: str, **kwargs) -> str:
        language = kwargs.get("language", self._language)
        messages = self._to_messages(user_input)
        response = await self._chain.ainvoke({
            "messages": messages,
            "language": language,
        })
        return response
