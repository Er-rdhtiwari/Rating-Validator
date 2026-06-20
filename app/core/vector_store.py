import logging

from qdrant_client import QdrantClient
from qdrant_client.http import models

from app.config import Settings, get_settings
from app.schemas.documents import DocumentChunk, RetrievedChunk

logger = logging.getLogger(__name__)


class QdrantVectorStore:
    def __init__(
        self,
        settings: Settings | None = None,
        client: QdrantClient | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.collection_name = self.settings.qdrant_collection
        self.client = client or self._create_client()

    def _create_client(self) -> QdrantClient:
        mode = self.settings.qdrant_mode.lower()
        if mode == "memory" or self.settings.qdrant_host in {":memory:", "memory"}:
            return QdrantClient(":memory:")
        if mode == "local":
            self.settings.resolved_qdrant_path.mkdir(parents=True, exist_ok=True)
            return QdrantClient(path=str(self.settings.resolved_qdrant_path))
        return QdrantClient(host=self.settings.qdrant_host, port=self.settings.qdrant_port)

    def recreate_collection(self, vector_size: int) -> None:
        try:
            if self.client.collection_exists(self.collection_name):
                info = self.client.get_collection(self.collection_name)
                existing_size = info.config.params.vectors.size
                if existing_size != vector_size:
                    logger.info(
                        "Recreating Qdrant collection due to vector size mismatch: %s != %s",
                        existing_size,
                        vector_size,
                    )
                self.client.delete_collection(self.collection_name)

            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE,
                ),
            )
        except Exception as exc:
            raise RuntimeError(
                "Unable to prepare Qdrant collection. For embedded local mode, "
                f"check path {self.settings.resolved_qdrant_path}. For server mode, "
                f"ensure Qdrant is running at {self.settings.qdrant_host}:"
                f"{self.settings.qdrant_port}."
            ) from exc

    def upsert_chunks(self, chunks: list[DocumentChunk], embeddings: list[list[float]]) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError("Chunk and embedding counts must match")

        points = [
            models.PointStruct(
                id=index,
                vector=embedding,
                payload={
                    "chunk_id": chunk.id,
                    "text": chunk.text,
                    **chunk.metadata,
                },
            )
            for index, (chunk, embedding) in enumerate(zip(chunks, embeddings), start=1)
        ]
        try:
            self.client.upsert(collection_name=self.collection_name, points=points)
        except Exception as exc:
            raise RuntimeError("Unable to upsert chunks into Qdrant") from exc

    def search(self, query_embedding: list[float], top_k: int = 5) -> list[RetrievedChunk]:
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=top_k,
                with_payload=True,
            )
        except AttributeError:
            results = self.client.query_points(
                collection_name=self.collection_name,
                query=query_embedding,
                limit=top_k,
                with_payload=True,
            ).points
        except Exception as exc:
            raise RuntimeError("Unable to search Qdrant collection") from exc

        chunks: list[RetrievedChunk] = []
        for item in results:
            payload = item.payload or {}
            text = str(payload.get("text", ""))
            metadata = {key: value for key, value in payload.items() if key != "text"}
            chunks.append(
                RetrievedChunk(
                    text=text,
                    metadata=metadata,
                    score=float(item.score),
                )
            )
        return chunks

    def delete_collection(self) -> bool:
        if self.client.collection_exists(self.collection_name):
            self.client.delete_collection(self.collection_name)
            return True
        return False
