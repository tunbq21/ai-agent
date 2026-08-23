import time
from fastapi import APIRouter, HTTPException, Depends
from api.schemas import ChatRequest, ChatResponse, UsageInfo
from api.middleware import verify_token
import structlog

log = structlog.get_logger(__name__)
router = APIRouter(prefix="/v1", tags=["Chat"])


@router.post("/chat", response_model=ChatResponse, summary="Conversational AI")
async def chat(
    request: ChatRequest,
    _: dict = Depends(verify_token),
) -> ChatResponse:
    """
    Gửi tin nhắn tới conversational agent.

    - **message**: Nội dung tin nhắn (tối đa 4000 ký tự)
    - **session_id**: ID phiên hội thoại (tạo mới nếu không có)
    - **stream**: Bật streaming response
    """
    start = time.perf_counter()
    log.info("api.chat.request", session_id=request.session_id)

    try:
        from agents.orchestrator import build_orchestrator
        from langchain_core.messages import HumanMessage

        graph = build_orchestrator()
        result = await graph.ainvoke(
            {
                "messages": [HumanMessage(content=request.message)],
                "session_id": request.session_id,
                "route": "",
                "context": "",
                "response": "",
            },
            config={"configurable": {"thread_id": request.session_id}},
        )

        latency_ms = int((time.perf_counter() - start) * 1000)
        log.info("api.chat.done", session_id=request.session_id, latency_ms=latency_ms)

        return ChatResponse(
            response=result.get("response", ""),
            session_id=request.session_id,
            latency_ms=latency_ms,
        )

    except Exception as e:
        log.error("api.chat.error", error=str(e), session_id=request.session_id)
        raise HTTPException(status_code=500, detail=str(e))
