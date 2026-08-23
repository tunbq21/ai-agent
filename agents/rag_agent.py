from typing import Any
from langchain_core.output_parsers import StrOutputParser
from agents.base_agent import BaseAgent
from models.prompt_templates import RAG_PROMPT, get_current_date
import structlog

log = structlog.get_logger(__name__)


class RAGAgent(BaseAgent):
    """
    Retrieval-Augmented Generation agent.

    Kết hợp vector search để lấy context rồi sinh câu trả lời.

    Usage:
        agent = RAGAgent(retriever=my_retriever)
        response = await agent.run("Chính sách hoàn tiền?")
    """

    def __init__(self, retriever=None, **kwargs) -> None:
        self._retriever = retriever
        super().__init__(**kwargs)

    def _build_chain(self) -> Any:
        return RAG_PROMPT | self._llm | StrOutputParser()

    async def _invoke(self, user_input: str, **kwargs) -> str:
        # Lấy context từ retriever nếu có
        context = ""
        if self._retriever:
            docs = await self._retriever.ainvoke(user_input)
            context = "\n\n".join(doc.page_content for doc in docs)
            log.info("rag.retrieved", doc_count=len(docs))

        messages = self._to_messages(user_input)
        response = await self._chain.ainvoke({
            "messages": messages,
            "context": context,
            "current_date": get_current_date(),
        })
        return response
