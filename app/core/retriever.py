from app.core.embeddings import EmbeddingProvider
from app.core.vector_store import QdrantVectorStore
from app.schemas.documents import RetrievedChunk


def retrieve_context(
    query: str,
    top_k: int = 5,
    embedding_provider: EmbeddingProvider | None = None,
    vector_store: QdrantVectorStore | None = None,
) -> list[RetrievedChunk]:
    provider = embedding_provider or EmbeddingProvider()
    store = vector_store or QdrantVectorStore()
    query_embedding = provider.embed_query(query)
    chunks = store.search(query_embedding=query_embedding, top_k=top_k)
    if not chunks:
        raise LookupError("No relevant requirement chunks found. Human review is required.")
    return chunks

