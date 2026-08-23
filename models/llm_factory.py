from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.language_models import BaseChatModel
from config.settings import settings
import structlog

log = structlog.get_logger(__name__)


def get_llm(
    provider: str = "openai",
    model: str | None = None,
    temperature: float | None = None,
    streaming: bool = False,
    **kwargs,
) -> BaseChatModel:
    """
    Factory để khởi tạo LLM — không hardcode provider.

    Args:
        provider: "openai" hoặc "google"
        model: Override model name (mặc định lấy từ settings)
        temperature: Override temperature (mặc định lấy từ settings)
        streaming: Bật streaming mode
        **kwargs: Các param bổ sung truyền thẳng vào LLM

    Returns:
        BaseChatModel instance đã được cấu hình

    Raises:
        ValueError: Nếu provider không được hỗ trợ
    """
    log.debug("llm.factory.init", provider=provider, model=model)

    if provider == "openai":
        return ChatOpenAI(
            api_key=settings.OPENAI_API_KEY,
            model=model or settings.OPENAI_MODEL,
            temperature=temperature if temperature is not None else settings.OPENAI_TEMPERATURE,
            streaming=streaming,
            **kwargs,
        )

    if provider == "google":
        return ChatGoogleGenerativeAI(
            google_api_key=settings.GOOGLE_API_KEY,
            model=model or settings.GOOGLE_MODEL,
            temperature=temperature if temperature is not None else 0.0,
            **kwargs,
        )

    raise ValueError(
        f"Unsupported LLM provider: '{provider}'. "
        f"Supported: 'openai', 'google'"
    )
