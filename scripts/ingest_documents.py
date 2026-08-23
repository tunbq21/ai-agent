"""
Script: Nạp tài liệu vào vector store.

Usage:
    python scripts/ingest_documents.py --source ./docs --collection my_docs
    python scripts/ingest_documents.py --source https://example.com/page
"""

import argparse
import asyncio
from pathlib import Path
import structlog
from config.logging_config import setup_logging

setup_logging()
log = structlog.get_logger(__name__)


async def ingest_from_directory(directory: str, collection_name: str) -> int:
    """Nạp tất cả PDF/DOCX/TXT trong thư mục vào vector store."""
    from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from retrievers.vector_store import get_vector_store

    log.info("ingest.start", source=directory, collection=collection_name)

    loader = DirectoryLoader(
        directory,
        glob="**/*.{pdf,docx,txt,md}",
        loader_cls=PyPDFLoader,
        show_progress=True,
    )
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ".", "!", "?", " ", ""],
    )
    chunks = splitter.split_documents(docs)

    store = get_vector_store(collection_name)
    store.add_documents(chunks)

    log.info("ingest.done", docs_loaded=len(docs), chunks_created=len(chunks))
    return len(chunks)


async def main():
    parser = argparse.ArgumentParser(description="Ingest documents into vector store")
    parser.add_argument("--source", required=True, help="Directory path hoặc URL")
    parser.add_argument("--collection", default="ai_agent_docs", help="Collection name")
    args = parser.parse_args()

    source = Path(args.source)
    if source.is_dir():
        count = await ingest_from_directory(str(source), args.collection)
        print(f"\n✅ Đã nạp {count} chunks vào collection '{args.collection}'")
    else:
        print(f"❌ Nguồn '{args.source}' không hợp lệ (chỉ hỗ trợ directory)")


if __name__ == "__main__":
    asyncio.run(main())
