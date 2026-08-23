from langchain_community.vectorstores import Chroma
from langchain_core.vectorstores import VectorStore
from retrievers.embeddings import get_embeddings
from config.settings import settings
import structlog

log = structlog.get_logger(__name__)

_store_cache: VectorStore | None = None


def get_vector_store(collection_name: str = "ai_agent_docs") -> VectorStore:
    """
    Trả về vector store instance (singleton per collection).

    Args:
        collection_name: Tên collection trong ChromaDB

    Returns:
        VectorStore instance
    """
    global _store_cache
    if _store_cache is None:
        log.info("vectorstore.init", collection=collection_name, backend="chroma")
        _store_cache = Chroma(
            collection_name=collection_name,
            embedding_function=get_embeddings(),
            persist_directory=settings.CHROMA_PERSIST_DIR,
        )
    return _store_cache


def get_retriever(collection_name: str = "ai_agent_docs", top_k: int = 5):
    """
    Trả về retriever từ vector store.

    Args:
        collection_name: Tên collection
        top_k: Số tài liệu trả về

    Returns:
        VectorStoreRetriever
    """
    store = get_vector_store(collection_name)
    return store.as_retriever(search_kwargs={"k": top_k})
