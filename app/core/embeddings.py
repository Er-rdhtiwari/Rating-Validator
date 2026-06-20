import hashlib
import math

from app.config import Settings, get_settings


class EmbeddingProvider:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if self.settings.is_openai_enabled:
            return self._embed_with_openai(texts)
        return [self._mock_embedding(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]

    def _mock_embedding(self, text: str) -> list[float]:
        dim = self.settings.mock_embedding_dim
        vector = [0.0] * dim
        tokens = [token.strip(".,:;()[]").lower() for token in text.split()]
        for token in tokens:
            if not token:
                continue
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % dim
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [round(value / norm, 8) for value in vector]

    def _embed_with_openai(self, texts: list[str]) -> list[list[float]]:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError(
                "OpenAI Mode requires the openai package. Install requirements.txt."
            ) from exc

        client = OpenAI(api_key=self.settings.openai_api_key)
        response = client.embeddings.create(
            model=self.settings.openai_embedding_model,
            input=texts,
        )
        return [item.embedding for item in response.data]

