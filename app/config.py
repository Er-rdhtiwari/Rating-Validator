from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    ai_provider: str = Field(default="mock", alias="AI_PROVIDER")
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_chat_model: str = Field(default="gpt-4o", alias="OPENAI_CHAT_MODEL")
    openai_embedding_model: str = Field(
        default="text-embedding-3-small", alias="OPENAI_EMBEDDING_MODEL"
    )
    qdrant_mode: str = Field(default="local", alias="QDRANT_MODE")
    qdrant_host: str = Field(default="localhost", alias="QDRANT_HOST")
    qdrant_port: int = Field(default=6333, alias="QDRANT_PORT")
    qdrant_collection: str = Field(
        default="rating_validator_docs", alias="QDRANT_COLLECTION"
    )
    qdrant_path: Path = Field(default=Path("data/qdrant"), alias="QDRANT_PATH")
    mock_embedding_dim: int = Field(default=384, alias="MOCK_EMBEDDING_DIM")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    project_root: Path = Path(__file__).resolve().parents[1]
    sample_docs_dir: Path = project_root / "data" / "sample_docs"
    input_dir: Path = project_root / "data" / "input"
    output_dir: Path = project_root / "data" / "output"

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", populate_by_name=True, extra="ignore"
    )

    @property
    def is_openai_enabled(self) -> bool:
        return self.ai_provider.lower() == "openai" and bool(self.openai_api_key)

    @property
    def resolved_qdrant_path(self) -> Path:
        if self.qdrant_path.is_absolute():
            return self.qdrant_path
        return self.project_root / self.qdrant_path


@lru_cache
def get_settings() -> Settings:
    return Settings()
