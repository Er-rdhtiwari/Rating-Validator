import logging

from app.config import Settings, get_settings
from app.core.chunker import chunk_document
from app.core.document_loader import load_documents
from app.core.embeddings import EmbeddingProvider
from app.core.vector_store import QdrantVectorStore
from app.schemas.documents import IngestionResult

logger = logging.getLogger(__name__)


def run_ingestion(
    settings: Settings | None = None,
    vector_store: QdrantVectorStore | None = None,
    embedding_provider: EmbeddingProvider | None = None,
) -> IngestionResult:
    settings = settings or get_settings()
    store = vector_store or QdrantVectorStore(settings=settings)
    provider = embedding_provider or EmbeddingProvider(settings=settings)

    documents = load_documents(settings.sample_docs_dir)
    chunks = []
    for path, text in documents:
        chunks.extend(chunk_document(path, text))

    if not chunks:
        raise RuntimeError("No chunks were generated from sample documents")

    embeddings = provider.embed_texts([chunk.text for chunk in chunks])
    vector_size = len(embeddings[0])
    store.recreate_collection(vector_size=vector_size)
    store.upsert_chunks(chunks=chunks, embeddings=embeddings)

    logger.info("Indexed %s chunks from %s documents", len(chunks), len(documents))
    return IngestionResult(
        collection=settings.qdrant_collection,
        documents_read=len(documents),
        chunks_indexed=len(chunks),
        status="indexed",
    )

