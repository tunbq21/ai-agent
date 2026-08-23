from typing import Any
from langchain_core.output_parsers import StrOutputParser
from agents.base_agent import BaseAgent
from models.prompt_templates import CHAT_PROMPT, get_current_date
import structlog

log = structlog.get_logger(__name__)


class ChatAgent(BaseAgent):
    """
    Conversational agent với memory hỗ trợ multi-turn dialogue.

    Usage:
        agent = ChatAgent()
        response = await agent.run("Xin chào!")
    """

    def _build_chain(self) -> Any:
        return CHAT_PROMPT | self._llm | StrOutputParser()

    async def _invoke(self, user_input: str, **kwargs) -> str:
        messages = self._to_messages(user_input)
        response = await self._chain.ainvoke({
            "messages": messages,
            "current_date": get_current_date(),
        })
        return response
