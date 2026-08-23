import time
from fastapi import APIRouter, HTTPException, Depends
from api.schemas import AgentRunRequest, AgentRunResponse
from api.middleware import verify_token
import structlog

log = structlog.get_logger(__name__)
router = APIRouter(prefix="/v1", tags=["Agent"])


@router.post("/agent/run", response_model=AgentRunResponse, summary="Run agentic workflow")
async def agent_run(
    request: AgentRunRequest,
    _: dict = Depends(verify_token),
) -> AgentRunResponse:
    """
    Chạy agentic workflow với task phức tạp.

    Agent sẽ tự động sử dụng tools, tìm kiếm thông tin và hoàn thành task.
    """
    start = time.perf_counter()
    log.info("api.agent.run", session_id=request.session_id)

    try:
        from agents.orchestrator import build_orchestrator
        from langchain_core.messages import HumanMessage

        graph = build_orchestrator()
        result = await graph.ainvoke(
            {
                "messages": [HumanMessage(content=request.task)],
                "session_id": request.session_id,
                "route": "",
                "context": request.context,
                "response": "",
            },
            config={"configurable": {"thread_id": request.session_id}},
        )

        latency_ms = int((time.perf_counter() - start) * 1000)
        return AgentRunResponse(
            result=result.get("response", ""),
            session_id=request.session_id,
            latency_ms=latency_ms,
        )

    except Exception as e:
        log.error("api.agent.run.error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
