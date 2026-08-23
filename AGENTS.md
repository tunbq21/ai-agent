# AGENTS.md — AI Agent Project

> Tài liệu kỹ thuật nội bộ cho toàn bộ team developer.  
> Mọi contributor **phải đọc** file này trước khi bắt đầu code.

---

## 📌 Tổng quan dự án

Dự án xây dựng một hệ thống **AI Agent** production-grade sử dụng **Python**, **LangChain** và **LangGraph**. Hệ thống hỗ trợ đầy đủ các capability:

| Capability | Mô tả |
|---|---|
| 💬 Conversational AI | Chatbot thông minh, có memory, multi-turn |
| 📚 RAG | Retrieval-Augmented Generation — tìm kiếm tài liệu nội bộ |
| 🔁 Agentic Workflow | Tự động hóa tác vụ multi-step |
| 💻 Code Generation | Tạo, review, debug code tự động |
| 📊 Data Analysis | Phân tích dữ liệu, tạo báo cáo |
| 🤝 Multi-Agent | Nhiều agent phối hợp song song / tuần tự |
| 🔧 Tool Use | Gọi API bên ngoài, function calling |

---

## 🗂️ Cấu trúc thư mục

```
ai-agent/
│
├── agents/                    # Định nghĩa từng agent
│   ├── base_agent.py          # Base class chung cho tất cả agents
│   ├── chat_agent.py          # Conversational agent
│   ├── rag_agent.py           # RAG agent
│   ├── code_agent.py          # Code generation agent
│   ├── data_agent.py          # Data analysis agent
│   └── orchestrator.py        # Multi-agent orchestrator (LangGraph)
│
├── graphs/                    # LangGraph graph definitions
│   ├── chat_graph.py          # Graph cho conversational flow
│   ├── rag_graph.py           # Graph cho RAG pipeline
│   └── multi_agent_graph.py   # Graph cho multi-agent workflow
│
├── tools/                     # Custom tools cho agents
│   ├── __init__.py
│   ├── search_tools.py        # Web search, document search
│   ├── code_tools.py          # Code execution, linting
│   ├── data_tools.py          # Data fetching, SQL, CSV
│   └── api_tools.py           # External API integrations
│
├── memory/                    # Memory management
│   ├── short_term.py          # In-context / buffer memory
│   ├── long_term.py           # Vector store memory (Chroma, Pinecone)
│   └── checkpointer.py        # LangGraph state checkpointing
│
├── retrievers/                # RAG components
│   ├── document_loader.py     # PDF, DOCX, URL loader
│   ├── embeddings.py          # Embedding model setup
│   ├── vector_store.py        # Vector DB wrapper
│   └── retriever.py           # Retrieval chain logic
│
├── models/                    # LLM configuration
│   ├── llm_factory.py         # Factory khởi tạo LLM (OpenAI, Gemini, Claude...)
│   └── prompt_templates.py    # Tất cả prompt templates
│
├── api/                       # API layer (FastAPI)
│   ├── main.py                # FastAPI app entry point
│   ├── routes/
│   │   ├── chat.py            # /v1/chat endpoint
│   │   ├── agent.py           # /v1/agent endpoint
│   │   └── health.py          # /health endpoint
│   ├── middleware.py          # Auth, logging, rate limiting
│   └── schemas.py             # Pydantic request/response models
│
├── config/                    # Configuration
│   ├── settings.py            # Pydantic Settings (env vars)
│   └── logging_config.py      # Logging setup
│
├── tests/                     # Tests
│   ├── unit/                  # Unit tests cho từng component
│   ├── integration/           # Integration tests cho agents
│   └── e2e/                   # End-to-end tests
│
├── scripts/                   # Utility scripts
│   ├── ingest_documents.py    # Nạp tài liệu vào vector store
│   └── seed_memory.py         # Khởi tạo memory ban đầu
│
├── .env.example               # Mẫu file .env — KHÔNG commit .env thật
├── pyproject.toml             # Dependencies & project metadata
├── Dockerfile                 # Container image
├── docker-compose.yml         # Local development stack
└── AGENTS.md                  # File này
```

---

## ⚙️ Tech Stack

### Core
| Thành phần | Package | Version |
|---|---|---|
| AI Framework | `langchain` | `>=0.3` |
| Agent Orchestration | `langgraph` | `>=0.2` |
| LLM Provider | `langchain-openai` / `langchain-google-genai` | latest |
| API Server | `fastapi` + `uvicorn` | `>=0.110` |
| Data Validation | `pydantic` + `pydantic-settings` | `>=2.0` |
| Vector Store | `chromadb` (dev) / `pinecone-client` (prod) | latest |
| Embeddings | `langchain-community` | latest |

### Infrastructure
| Thành phần | Công nghệ |
|---|---|
| Container | Docker + Docker Compose |
| CI/CD | GitHub Actions |
| Secret Management | `.env` (dev) / Secret Manager (prod) |
| Logging | `structlog` + JSON format |
| Monitoring | LangSmith (tracing) |

---

## 🚀 Thiết lập môi trường phát triển

### 1. Clone & cài dependencies

```bash
git clone <repo-url>
cd ai-agent

# Tạo virtual environment
python -m venv .venv
source .venv/bin/activate      # Linux/macOS
.venv\Scripts\activate         # Windows

# Cài dependencies
pip install -e ".[dev]"
```

### 2. Cấu hình biến môi trường

```bash
cp .env.example .env
# Chỉnh sửa .env với các API keys
```

### 3. Chạy local

```bash
# Khởi động toàn bộ stack (API + vector DB + dependencies)
docker-compose up -d

# Hoặc chạy API server trực tiếp
uvicorn api.main:app --reload --port 8000
```

API sẽ chạy tại: `http://localhost:8000`  
Swagger UI: `http://localhost:8000/docs`

---

## 🔐 Environment Variables

File `.env` cần có các biến sau. **Không bao giờ commit `.env` vào git.**

```dotenv
# ── LLM Provider ──────────────────────────────────────
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o                  # Model mặc định
OPENAI_TEMPERATURE=0.0               # 0.0 = deterministic (production)

# Nếu dùng Google Gemini
GOOGLE_API_KEY=AIza...
GOOGLE_MODEL=gemini-2.0-flash

# ── LangSmith (Tracing & Monitoring) ──────────────────
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls__...
LANGCHAIN_PROJECT=ai-agent-prod

# ── Vector Store ───────────────────────────────────────
# Development: ChromaDB (local, không cần account)
CHROMA_PERSIST_DIR=./data/chroma_db

# Production: Pinecone
PINECONE_API_KEY=...
PINECONE_INDEX_NAME=ai-agent-index
PINECONE_ENVIRONMENT=us-east-1-aws

# ── Embedding Model ────────────────────────────────────
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSION=1536

# ── API Server ─────────────────────────────────────────
APP_ENV=development                  # development | staging | production
APP_HOST=0.0.0.0
APP_PORT=8000
API_SECRET_KEY=your-secret-key-here
CORS_ORIGINS=["http://localhost:3000"]

# ── Database (lưu conversation history) ───────────────
DATABASE_URL=postgresql://user:pass@localhost:5432/ai_agent

# ── Memory / Checkpointing ─────────────────────────────
CHECKPOINTER_BACKEND=memory          # memory | postgres | redis
REDIS_URL=redis://localhost:6379
```

---

## 🏗️ Kiến trúc hệ thống

### LangGraph State Machine

Mọi agent workflow đều được định nghĩa dưới dạng **LangGraph StateGraph**:

```
[User Input]
     │
     ▼
[Router Node]  ──→  phân loại intent
     │
     ├──→ [Chat Agent Node]
     ├──→ [RAG Agent Node]
     ├──→ [Code Agent Node]
     ├──→ [Data Agent Node]
     └──→ [Multi-Agent Orchestrator]
                    │
          ┌─────────┼─────────┐
          ▼         ▼         ▼
       [Agent A] [Agent B] [Agent C]
          │         │         │
          └─────────┼─────────┘
                    ▼
            [Aggregator Node]
                    │
                    ▼
            [Response Node]
```

### Multi-Agent Pattern (Supervisor)

- **Orchestrator** nhận task tổng thể và phân công cho sub-agents
- Mỗi **sub-agent** có tools và memory độc lập
- Orchestrator tổng hợp kết quả cuối và trả về user

### State Management

LangGraph sử dụng **persistent state** qua Checkpointer:
- `MemorySaver` — Development (in-memory, reset khi restart)
- `PostgresSaver` — Production (persist qua DB)
- `RedisSaver` — Production (high-throughput, TTL support)

---

## 📐 Coding Conventions

### Nguyên tắc bắt buộc

1. **Type hints** cho mọi function signature
2. **Docstring** theo Google Style cho mọi class và public method
3. **Pydantic models** cho mọi input/output của agent
4. **Không hardcode** API keys, prompts, hay model names — dùng `config/settings.py`
5. **Async by default** — mọi agent node phải là `async def`

### Cấu trúc một Agent Node (LangGraph)

```python
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage
import operator


# 1. Định nghĩa State — dùng TypedDict
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]
    context: str
    next_action: str


# 2. Định nghĩa Node — luôn async
async def my_agent_node(state: AgentState) -> dict:
    """
    Xử lý một bước trong agent workflow.

    Args:
        state: Current agent state từ LangGraph

    Returns:
        dict chứa các keys cần update trong state
    """
    # Logic xử lý
    response = await llm.ainvoke(state["messages"])
    return {
        "messages": [response],
        "next_action": "done"
    }


# 3. Build & compile graph
def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)
    graph.add_node("my_agent", my_agent_node)
    graph.set_entry_point("my_agent")
    graph.add_edge("my_agent", END)
    return graph.compile(checkpointer=checkpointer)
```

### Cấu trúc một Tool

```python
from langchain_core.tools import tool
from pydantic import BaseModel, Field


class SearchInput(BaseModel):
    query: str = Field(description="Câu truy vấn tìm kiếm")
    max_results: int = Field(default=5, description="Số kết quả tối đa")


@tool("search_documents", args_schema=SearchInput)
async def search_documents(query: str, max_results: int = 5) -> str:
    """
    Tìm kiếm tài liệu trong vector store nội bộ.

    Args:
        query: Câu truy vấn
        max_results: Số kết quả tối đa trả về

    Returns:
        Chuỗi kết quả tìm kiếm đã được format
    """
    # Implementation ở đây
    ...
```

### Cấu trúc Prompt Template

```python
# models/prompt_templates.py
from langchain_core.prompts import ChatPromptTemplate

RAG_SYSTEM_PROMPT = """Bạn là trợ lý AI chuyên nghiệp.

Sử dụng context dưới đây để trả lời câu hỏi.
Nếu không tìm thấy thông tin trong context, hãy nói rõ và không bịa đặt.

Context:
{context}

Ngày hiện tại: {current_date}
"""

RAG_PROMPT = ChatPromptTemplate.from_messages([
    ("system", RAG_SYSTEM_PROMPT),
    ("human", "{question}"),
])
```

### LLM Factory

```python
# models/llm_factory.py
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from config.settings import settings


def get_llm(provider: str = "openai", **kwargs):
    """Factory để khởi tạo LLM — không hardcode provider."""
    if provider == "openai":
        return ChatOpenAI(
            model=settings.OPENAI_MODEL,
            temperature=settings.OPENAI_TEMPERATURE,
            **kwargs,
        )
    elif provider == "google":
        return ChatGoogleGenerativeAI(
            model=settings.GOOGLE_MODEL,
            **kwargs,
        )
    raise ValueError(f"Unknown provider: {provider}")
```

---

## 🧪 Testing

### Chạy tests

```bash
# Tất cả tests
pytest

# Unit tests only (không cần API keys)
pytest tests/unit/ -v

# Integration tests (cần API keys trong .env.test)
pytest tests/integration/ -v --env=test

# Với coverage report
pytest --cov=. --cov-report=html
open htmlcov/index.html
```

### Viết Unit Test

```python
# tests/unit/test_chat_agent.py
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from agents.chat_agent import ChatAgent


@pytest.fixture
def chat_agent():
    return ChatAgent()


@pytest.mark.asyncio
async def test_chat_agent_returns_response(chat_agent):
    """Agent phải trả về string response không rỗng."""
    with patch.object(chat_agent, "_llm") as mock_llm:
        mock_llm.ainvoke = AsyncMock(return_value=MagicMock(content="Xin chào!"))
        result = await chat_agent.run("Xin chào")

    assert result is not None
    assert len(result) > 0


@pytest.mark.asyncio
async def test_chat_agent_handles_empty_input(chat_agent):
    """Agent phải raise ValueError với input rỗng."""
    with pytest.raises(ValueError, match="Input không được rỗng"):
        await chat_agent.run("")
```

### Viết Integration Test

```python
# tests/integration/test_rag_pipeline.py
import pytest
from graphs.rag_graph import build_rag_graph


@pytest.mark.integration
@pytest.mark.asyncio
async def test_rag_returns_sourced_answer():
    """RAG phải trả về answer kèm sources."""
    graph = build_rag_graph()
    result = await graph.ainvoke({
        "messages": [("human", "Chính sách hoàn tiền là gì?")],
        "context": "",
    })

    assert "response" in result
    assert len(result.get("sources", [])) > 0
```

**Coverage target:** Tối thiểu **80%** cho `agents/`, `tools/`, `graphs/`.

---

## 📡 API Endpoints

### Base URL
- **Development:** `http://localhost:8000`
- **Staging:** `https://staging-api.yourproject.com`
- **Production:** `https://api.yourproject.com`

### Endpoints

| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| `POST` | `/v1/chat` | Bearer | Conversational agent |
| `POST` | `/v1/agent/run` | Bearer | Agentic workflow |
| `POST` | `/v1/rag/query` | Bearer | RAG query |
| `POST` | `/v1/documents/ingest` | Bearer | Nạp tài liệu |
| `GET` | `/v1/sessions/{id}` | Bearer | Lấy lịch sử session |
| `DELETE` | `/v1/sessions/{id}` | Bearer | Xóa session |
| `GET` | `/health` | — | Health check |
| `GET` | `/metrics` | — | Prometheus metrics |

### Request / Response Schema

```json
// POST /v1/chat — Request
{
  "message": "Giải thích về LangGraph là gì?",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "stream": false,
  "config": {
    "max_tokens": 1000,
    "temperature": 0.0
  }
}

// POST /v1/chat — Response
{
  "response": "LangGraph là một framework...",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "sources": [],
  "run_id": "ls-run-abc123",
  "usage": {
    "prompt_tokens": 150,
    "completion_tokens": 300,
    "total_tokens": 450
  },
  "latency_ms": 1230
}
```

### Error Response

```json
{
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Quá giới hạn request. Vui lòng thử lại sau 60 giây.",
    "retry_after": 60
  }
}
```

---

## 📊 Observability & Monitoring

### LangSmith Tracing

Mọi agent run được trace tự động khi `LANGCHAIN_TRACING_V2=true`.  
Xem traces tại: [smith.langchain.com](https://smith.langchain.com)

```python
from langsmith import traceable

# Thêm custom trace cho business logic quan trọng
@traceable(
    name="document_retrieval",
    metadata={"retriever_type": "hybrid", "version": "2.0"}
)
async def retrieve_documents(query: str) -> list:
    ...
```

### Structured Logging (structlog)

```python
import structlog

log = structlog.get_logger(__name__)

# Luôn kèm context đủ để debug production
log.info(
    "agent.run.completed",
    agent_type="rag",
    session_id=session_id,
    run_id=run_id,
    latency_ms=elapsed,
    token_usage=usage.dict(),
)

log.error(
    "tool.call.failed",
    tool_name="search_documents",
    error=str(e),
    session_id=session_id,
)
```

**Log levels:**
| Level | Khi nào dùng |
|---|---|
| `DEBUG` | Chỉ development — giá trị biến, intermediate state |
| `INFO` | Lifecycle events — agent start/end, tool call, response sent |
| `WARNING` | Non-critical — retry, fallback, slow response |
| `ERROR` | Lỗi cần xử lý — tool failure, LLM timeout |
| `CRITICAL` | System failure — DB down, OOM |

---

## 🔒 Security

### Quy tắc bắt buộc

- [ ] **Không bao giờ** log nội dung message của user ở production
- [ ] Validate và sanitize mọi user input qua Pydantic trước khi đưa vào prompt
- [ ] Rate limiting trên tất cả endpoints (`slowapi`)
- [ ] Authentication bắt buộc cho mọi endpoint (trừ `/health`, `/metrics`)
- [ ] Prompt injection protection cho mọi input

### Prompt Injection Prevention

```python
import re
from fastapi import HTTPException

INJECTION_PATTERNS = [
    r"ignore (previous|all) instructions",
    r"(system|assistant)\s*prompt",
    r"jailbreak",
    r"<\|.*?\|>",         # Special tokens (GPT format)
    r"\[\[.*?\]\]",       # Gemini special tokens
]

def sanitize_user_input(text: str) -> str:
    """
    Lọc prompt injection patterns khỏi user input.
    Raise HTTPException 400 nếu phát hiện pattern nguy hiểm.
    """
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            raise HTTPException(
                status_code=400,
                detail="Input chứa nội dung không được phép."
            )
    # Hard limit để tránh token overflow
    return text.strip()[:4000]
```

### Authentication (JWT)

```python
# api/middleware.py
from fastapi import Security, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt

security = HTTPBearer()

async def verify_token(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> dict:
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.API_SECRET_KEY,
            algorithms=["HS256"]
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token đã hết hạn")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Token không hợp lệ")
```

---

## 🚢 Deployment

### Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install dependencies trước (tận dụng Docker layer cache)
COPY pyproject.toml .
RUN pip install --no-cache-dir -e .

COPY . .

EXPOSE 8000

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

### docker-compose.yml (Development)

```yaml
version: "3.9"
services:
  api:
    build: .
    ports:
      - "8000:8000"
    env_file: .env
    depends_on:
      - chroma
      - redis
    volumes:
      - .:/app          # Hot reload trong dev

  chroma:
    image: chromadb/chroma:latest
    ports:
      - "8001:8000"
    volumes:
      - chroma_data:/chroma/chroma

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  chroma_data:
```

### Pre-deploy Checklist

```bash
# 1. Unit tests phải pass
pytest tests/unit/ --tb=short -q

# 2. Integration tests phải pass
pytest tests/integration/ --tb=short -q

# 3. Lint & type check
ruff check .
mypy agents/ tools/ api/ --ignore-missing-imports

# 4. Security scan
pip audit

# 5. Build Docker image (no cache để đảm bảo sạch)
docker build -t ai-agent:latest . --no-cache

# 6. Smoke test container
docker run --rm --env-file .env -p 8000:8000 ai-agent:latest &
sleep 5 && curl http://localhost:8000/health
```

### Production Checklist

- [ ] Tất cả env vars được set trong Secret Manager (không để trong code)
- [ ] `APP_ENV=production` được set
- [ ] `OPENAI_TEMPERATURE=0.0` để tối ưu consistency
- [ ] `LANGCHAIN_TRACING_V2=true` với production LangSmith project
- [ ] Rate limiting đã được bật và test
- [ ] Health check endpoint trả về HTTP 200
- [ ] Alerts cấu hình khi error rate > 1% hoặc latency p95 > 5s
- [ ] Database migrations đã chạy
- [ ] Rollback plan đã sẵn sàng

---

## 🌿 Git Workflow

### Branch naming

```
main              # Production-ready — protected, merge via PR only
develop           # Integration branch — merge feature branches vào đây
feature/<name>    # Tính năng mới        e.g. feature/multi-agent-support
fix/<name>        # Bug fix              e.g. fix/memory-leak-in-rag
hotfix/<name>     # Urgent production fix e.g. hotfix/token-validation
```

### Commit message (Conventional Commits)

```
feat(rag): thêm hybrid search kết hợp BM25 và semantic
fix(agent): sửa lỗi memory không được clear giữa các session
docs(api): cập nhật OpenAPI schema cho /v1/chat
test(tools): thêm unit tests cho search_documents tool
refactor(graph): tách multi_agent_graph thành các module nhỏ hơn
perf(embeddings): cache embedding model để giảm cold start
```

### Pull Request Rules

1. Mọi PR **phải** có ít nhất **1 reviewer** approve
2. CI pipeline **phải pass** (tests + lint + type check + security scan)
3. Code coverage **không được giảm** so với base branch
4. PR description phải có: **Vấn đề gì? (Why)** và **Thay đổi gì? (What)**
5. **Squash merge** vào `develop`, **merge commit** vào `main`

---

## ❓ FAQ

**Q: Chọn model nào cho production?**  
A: `gpt-4o` cho tasks phức tạp (RAG, multi-agent), `gpt-4o-mini` cho tasks đơn giản/high-volume (classification, routing). Cấu hình qua `OPENAI_MODEL` env var.

**Q: Làm sao thêm tool mới cho agent?**  
A: (1) Tạo hàm trong `tools/<category>_tools.py` với `@tool` decorator. (2) Đăng ký tool vào danh sách tools của agent trong `agents/<agent>.py`. (3) Thêm unit test trong `tests/unit/`.

**Q: LangGraph state bị reset sau mỗi request?**  
A: Đúng nếu dùng `MemorySaver`. Để persist state giữa các request, dùng `PostgresSaver` hoặc `RedisSaver` và luôn truyền `thread_id` (= `session_id` của user).

**Q: Làm sao debug một agent run bị lỗi?**  
A: Lấy `run_id` từ API response, vào [smith.langchain.com](https://smith.langchain.com) và tìm theo `run_id`. Toàn bộ trace (input/output của mỗi node, tool calls, latency) đều được ghi lại.

**Q: Giới hạn context window như thế nào?**  
A: Xử lý trong `memory/short_term.py` với `ConversationTokenBufferMemory(max_token_limit=...)`. Đừng để LLM tự truncate — sẽ mất các message đầu không có thông báo.

**Q: Làm sao chạy nhiều agent song song?**  
A: Dùng `Send` API của LangGraph trong multi-agent graph. Xem ví dụ trong `graphs/multi_agent_graph.py`.

**Q: Embed document lớn vào RAG?**  
A: Dùng `RecursiveCharacterTextSplitter` với `chunk_size=1000, chunk_overlap=200`. Tránh chunk quá nhỏ (mất context) hoặc quá lớn (tốn token, giảm precision).

---

## 📞 Resources

| Resource | Link |
|---|---|
| LangChain Docs | https://python.langchain.com/docs |
| LangGraph Docs | https://langchain-ai.github.io/langgraph |
| LangGraph How-Tos | https://langchain-ai.github.io/langgraph/how-tos |
| LangSmith | https://smith.langchain.com |
| OpenAI API Reference | https://platform.openai.com/docs/api-reference |
| FastAPI Docs | https://fastapi.tiangolo.com |
| Pydantic v2 Docs | https://docs.pydantic.dev/latest |

---

*Cập nhật lần cuối: 2026-08-23 · Mọi thắc mắc về file này, liên hệ team lead.*
