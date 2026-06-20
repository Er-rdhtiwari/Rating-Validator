from pathlib import Path

from app.config import Settings
from app.core.embeddings import EmbeddingProvider
from app.services.sample_data_service import create_sample_data


def test_sample_data_creation(tmp_path: Path) -> None:
    settings = Settings(
        sample_docs_dir=tmp_path / "sample_docs",
        input_dir=tmp_path / "input",
        output_dir=tmp_path / "output",
    )

    result = create_sample_data(settings=settings)

    assert len(result["documents"]) == 3
    assert (settings.sample_docs_dir / "hld_rating_validator.md").exists()
    assert (settings.input_dir / "mock_execution_results.csv").exists()


def test_mock_embeddings_are_deterministic() -> None:
    settings = Settings(ai_provider="mock", mock_embedding_dim=384)
    provider = EmbeddingProvider(settings=settings)

    first = provider.embed_query("Voice UK India VOICE100")
    second = provider.embed_query("Voice UK India VOICE100")

    assert first == second
    assert len(first) == 384
    assert any(value != 0 for value in first)

