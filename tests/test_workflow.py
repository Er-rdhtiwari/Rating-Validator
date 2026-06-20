from pathlib import Path

from qdrant_client import QdrantClient

from app.config import Settings
from app.core.embeddings import EmbeddingProvider
from app.core.vector_store import QdrantVectorStore
from app.services.workflow_service import run_full_workflow


def test_full_workflow_mock_mode(tmp_path: Path) -> None:
    settings = Settings(
        ai_provider="mock",
        qdrant_host=":memory:",
        qdrant_collection="rating_validator_docs",
        sample_docs_dir=tmp_path / "sample_docs",
        input_dir=tmp_path / "input",
        output_dir=tmp_path / "output",
        mock_embedding_dim=384,
    )
    client = QdrantClient(":memory:")
    store = QdrantVectorStore(settings=settings, client=client)
    provider = EmbeddingProvider(settings=settings)

    result = run_full_workflow(
        settings=settings,
        vector_store=store,
        embedding_provider=provider,
    )

    assert result["status"] == "completed"
    assert result["scope_test_cases"] == 18
    assert result["stp_test_cases"] == 18
    assert result["exit_report"]["failed_count"] == 2

    for filename in [
        "generated_scope.csv",
        "generated_scope.json",
        "generated_stp.csv",
        "generated_stp.xlsx",
        "generated_scripts.txt",
        "exit_report.md",
        "exit_report.json",
    ]:
        assert (settings.output_dir / filename).exists()


def test_full_workflow_local_qdrant_mode(tmp_path: Path) -> None:
    settings = Settings(
        ai_provider="mock",
        qdrant_mode="local",
        qdrant_path=tmp_path / "qdrant",
        qdrant_collection="rating_validator_docs",
        sample_docs_dir=tmp_path / "sample_docs",
        input_dir=tmp_path / "input",
        output_dir=tmp_path / "output",
        mock_embedding_dim=384,
    )

    result = run_full_workflow(settings=settings)

    assert result["status"] == "completed"
    assert result["retrieved_chunks"] == 8
    assert (tmp_path / "qdrant").exists()
    assert (settings.output_dir / "exit_report.md").exists()
