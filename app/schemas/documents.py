from pydantic import BaseModel, Field


class DocumentChunk(BaseModel):
    id: str
    text: str
    metadata: dict[str, str | int | float | None] = Field(default_factory=dict)


class RetrievedChunk(BaseModel):
    text: str
    metadata: dict[str, str | int | float | None] = Field(default_factory=dict)
    score: float


class IngestionResult(BaseModel):
    collection: str
    documents_read: int
    chunks_indexed: int
    status: str

