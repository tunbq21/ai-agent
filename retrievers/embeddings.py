from langchain_openai import OpenAIEmbeddings
from langchain_core.embeddings import Embeddings
from config.settings import settings
import structlog

log = structlog.get_logger(__name__)

_embeddings_cache: Embeddings | None = None


def get_embeddings() -> Embeddings:
    """
    Trả về embedding model đã được khởi tạo (singleton).

    Returns:
        Embeddings instance (OpenAI text-embedding-3-small mặc định)
    """
    global _embeddings_cache
    if _embeddings_cache is None:
        log.info("embeddings.init", model=settings.EMBEDDING_MODEL)
        _embeddings_cache = OpenAIEmbeddings(
            api_key=settings.OPENAI_API_KEY,
            model=settings.EMBEDDING_MODEL,
            dimensions=settings.EMBEDDING_DIMENSION,
        )
    return _embeddings_cache
