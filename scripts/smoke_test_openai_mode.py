from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from openpyxl import load_workbook
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import Settings
from app.core.embeddings import EmbeddingProvider
from app.core.retriever import retrieve_context
from app.core.vector_store import QdrantVectorStore
from app.services.ingestion_service import run_ingestion
from app.services.sample_data_service import create_sample_data
from app.services.workflow_service import run_full_workflow


REQUIRED_OUTPUTS = [
    "generated_scope.csv",
    "generated_scope.json",
    "generated_stp.csv",
    "generated_stp.xlsx",
    "generated_scripts.txt",
    "exit_report.md",
    "exit_report.json",
]

RAG_QUERIES = [
    "voice call UK to India VOICE100 bundle",
    "SMS Japan to China SMS50 bundle",
    "Zone 2 data DATA1GB exhaustion",
    "out of bundle roaming charge",
]

PLACEHOLDER_VALUES = {
    "",
    "your_key_here",
    "<actual key already present in .env>",
    "<your_openai_api_key>",
    "sk-your-key",
}


class SmokeFailure(Exception):
    pass


def _safe_error(exc: Exception) -> str:
    name = exc.__class__.__name__
    message = str(exc)
    if "api_key" in message.lower() or "authorization" in message.lower():
        return f"{name}: OpenAI authentication failed. Check OPENAI_API_KEY in .env."
    return f"{name}: {message}"


def _print_step(message: str) -> None:
    print(f"[OPENAI SMOKE] {message}")


def _load_settings() -> Settings:
    load_dotenv()
    try:
        settings = Settings()
    except ValidationError as exc:
        raise SmokeFailure(f"Invalid environment configuration: {exc}") from exc

    if settings.ai_provider.lower() != "openai":
        raise SmokeFailure("AI_PROVIDER must be set to openai for this smoke test.")

    if settings.openai_api_key.strip() in PLACEHOLDER_VALUES:
        raise SmokeFailure(
            "OPENAI_API_KEY is missing or still set as a placeholder. "
            "Set a real key in .env and rerun."
        )

    return settings


def _validate_collection(store: QdrantVectorStore, settings: Settings) -> None:
    if not store.client.collection_exists(settings.qdrant_collection):
        raise SmokeFailure(f"Qdrant collection was not created: {settings.qdrant_collection}")

    info = store.client.get_collection(settings.qdrant_collection)
    if not info.points_count:
        raise SmokeFailure("Qdrant collection exists but has no indexed points.")

    vector_size = info.config.params.vectors.size
    if vector_size <= 384:
        raise SmokeFailure(
            f"Expected OpenAI embedding dimension greater than mock dimension; got {vector_size}."
        )

    _print_step(
        f"Qdrant collection ready: {settings.qdrant_collection}, "
        f"points={info.points_count}, vector_size={vector_size}"
    )


def _validate_retrieval(
    provider: EmbeddingProvider,
    store: QdrantVectorStore,
) -> None:
    for query in RAG_QUERIES:
        results = retrieve_context(
            query=query,
            top_k=3,
            embedding_provider=provider,
            vector_store=store,
        )
        if not results:
            raise SmokeFailure(f"No RAG results returned for query: {query}")

        first = results[0]
        if not first.text.strip():
            raise SmokeFailure(f"Empty retrieved text for query: {query}")
        if not first.metadata:
            raise SmokeFailure(f"Missing retrieved metadata for query: {query}")
        if first.score is None:
            raise SmokeFailure(f"Missing retrieved score for query: {query}")

        _print_step(
            f"RAG query passed: {query!r} -> section={first.metadata.get('section')} "
            f"score={first.score:.4f}"
        )


def _validate_output_files(output_dir: Path) -> None:
    for filename in REQUIRED_OUTPUTS:
        path = output_dir / filename
        if not path.exists():
            raise SmokeFailure(f"Missing output file: {path}")
        if path.stat().st_size == 0:
            raise SmokeFailure(f"Output file is empty: {path}")

        if path.suffix == ".csv":
            df = pd.read_csv(path)
            if df.empty:
                raise SmokeFailure(f"CSV file has no rows: {path}")
        elif path.suffix == ".json":
            payload = json.loads(path.read_text(encoding="utf-8"))
            if not payload:
                raise SmokeFailure(f"JSON file is empty after parsing: {path}")
        elif path.suffix == ".xlsx":
            workbook = load_workbook(path)
            if not workbook.sheetnames:
                raise SmokeFailure(f"Excel file has no sheets: {path}")

    report_text = (output_dir / "exit_report.md").read_text(encoding="utf-8")
    for term in ["Total test cases", "Passed count", "Failed count", "Exit decision"]:
        if term not in report_text:
            raise SmokeFailure(f"exit_report.md missing summary field: {term}")

    script_text = (output_dir / "generated_scripts.txt").read_text(encoding="utf-8")
    for term in ["CREATE_TEST_CASE", "ASSERT_EXPECTED_CHARGE"]:
        if term not in script_text:
            raise SmokeFailure(f"generated_scripts.txt missing script term: {term}")

    _print_step("All generated output files passed quality checks.")


def _summarize(result: dict[str, Any]) -> None:
    report = result["exit_report"]
    _print_step(
        "Workflow completed: "
        f"scope={result['scope_test_cases']}, stp={result['stp_test_cases']}, "
        f"scripts={result['generated_scripts']}, failed={report['failed_count']}"
    )
    _print_step(f"Exit decision: {report['exit_decision']}")


def main() -> int:
    try:
        settings = _load_settings()
        provider = EmbeddingProvider(settings=settings)
        store = QdrantVectorStore(settings=settings)

        _print_step("OpenAI configuration loaded. API key is present and hidden.")
        _print_step(f"Qdrant mode: {settings.qdrant_mode}")

        _print_step("Creating sample data.")
        create_sample_data(settings=settings)

        _print_step("Running OpenAI embedding ingestion.")
        ingestion = run_ingestion(
            settings=settings,
            vector_store=store,
            embedding_provider=provider,
        )
        _print_step(
            f"Ingestion completed: documents={ingestion.documents_read}, "
            f"chunks={ingestion.chunks_indexed}"
        )

        _validate_collection(store, settings)
        _validate_retrieval(provider, store)

        _print_step("Running full LangGraph workflow in OpenAI Mode.")
        result = run_full_workflow(
            settings=settings,
            vector_store=store,
            embedding_provider=provider,
            create_samples=True,
            ingest_documents=True,
        )
        if result["status"] != "completed":
            raise SmokeFailure(f"Workflow did not complete. Status: {result['status']}")

        _summarize(result)
        _validate_output_files(settings.output_dir)

        print("\nOPENAI MODE SMOKE TEST: PASS")
        return 0
    except Exception as exc:
        print("\nOPENAI MODE SMOKE TEST: FAIL")
        print(_safe_error(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
