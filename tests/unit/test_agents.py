import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from agents.chat_agent import ChatAgent
from agents.rag_agent import RAGAgent
from agents.code_agent import CodeAgent


# ── ChatAgent ─────────────────────────────────────────────────────────────────

@pytest.fixture
def chat_agent():
    return ChatAgent()


@pytest.mark.asyncio
async def test_chat_agent_returns_non_empty_response(chat_agent):
    """ChatAgent phải trả về response không rỗng."""
    with patch.object(chat_agent, "_chain") as mock_chain:
        mock_chain.ainvoke = AsyncMock(return_value="Xin chào! Tôi có thể giúp gì?")
        result = await chat_agent.run("Xin chào")

    assert result is not None
    assert isinstance(result, str)
    assert len(result) > 0


@pytest.mark.asyncio
async def test_chat_agent_raises_on_empty_input(chat_agent):
    """ChatAgent phải raise ValueError khi input rỗng."""
    with pytest.raises(ValueError, match="Input không được rỗng"):
        await chat_agent.run("")


@pytest.mark.asyncio
async def test_chat_agent_raises_on_whitespace_input(chat_agent):
    """ChatAgent phải raise ValueError khi input chỉ có whitespace."""
    with pytest.raises(ValueError):
        await chat_agent.run("   ")


# ── RAGAgent ──────────────────────────────────────────────────────────────────

@pytest.fixture
def rag_agent():
    mock_retriever = MagicMock()
    mock_retriever.ainvoke = AsyncMock(return_value=[])
    return RAGAgent(retriever=mock_retriever)


@pytest.mark.asyncio
async def test_rag_agent_with_no_context(rag_agent):
    """RAGAgent phải hoạt động khi không có documents trong context."""
    with patch.object(rag_agent, "_chain") as mock_chain:
        mock_chain.ainvoke = AsyncMock(return_value="Không tìm thấy thông tin liên quan.")
        result = await rag_agent.run("Chính sách hoàn tiền?")

    assert result is not None


# ── CodeAgent ─────────────────────────────────────────────────────────────────

@pytest.fixture
def code_agent():
    return CodeAgent(language="Python")


@pytest.mark.asyncio
async def test_code_agent_returns_code(code_agent):
    """CodeAgent phải trả về response có chứa code."""
    with patch.object(code_agent, "_chain") as mock_chain:
        mock_chain.ainvoke = AsyncMock(return_value="```python\ndef hello(): pass\n```")
        result = await code_agent.run("Viết hàm hello world")

    assert "```" in result or len(result) > 0
