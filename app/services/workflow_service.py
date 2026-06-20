import uuid
from pathlib import Path
from typing import Any

from app.agents.graph import build_workflow_graph
from app.agents.state import WorkflowState
from app.config import Settings, get_settings
from app.core.embeddings import EmbeddingProvider
from app.core.exporters import export_csv, export_json, export_text, export_xlsx
from app.core.retriever import retrieve_context
from app.core.vector_store import QdrantVectorStore
from app.schemas.reports import ExitReport
from app.services.ingestion_service import run_ingestion
from app.services.sample_data_service import create_sample_data


def _render_exit_report(report: ExitReport) -> str:
    lines = [
        "# Rating Validator Exit Report",
        "",
        f"Request ID: {report.request_id}",
        f"Total test cases: {report.total_test_cases}",
        f"Passed count: {report.passed_count}",
        f"Failed count: {report.failed_count}",
        f"Pass percentage: {report.pass_percentage:.2f}%",
        f"Exit decision: {report.exit_decision}",
        "",
        "## Failed Case Details",
    ]
    if not report.failed_case_details:
        lines.append("No failed cases.")
    else:
        for item in report.failed_case_details:
            lines.extend(
                [
                    f"- {item.test_case_id}",
                    f"  Expected charge: {item.expected_charge:.2f} {item.currency}",
                    f"  Actual charge: {item.actual_charge:.2f} {item.currency}",
                    f"  Failure category: {item.failure_category}",
                    f"  Likely root cause: {item.likely_root_cause}",
                    f"  Requirement reference: {item.requirement_reference}",
                ]
            )

    lines.extend(["", "## Human Review Items"])
    if not report.human_review_items:
        lines.append("No human review items.")
    else:
        lines.extend(f"- {item}" for item in report.human_review_items)
    return "\n".join(lines) + "\n"


def _export_outputs(state: WorkflowState, output_dir: Path) -> dict[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "scope_csv": output_dir / "generated_scope.csv",
        "scope_json": output_dir / "generated_scope.json",
        "stp_csv": output_dir / "generated_stp.csv",
        "stp_xlsx": output_dir / "generated_stp.xlsx",
        "scripts": output_dir / "generated_scripts.txt",
        "report_md": output_dir / "exit_report.md",
        "report_json": output_dir / "exit_report.json",
    }

    scope = state.get("scope_test_cases", [])
    stp = state.get("stp_test_cases", [])
    scripts = state.get("generated_scripts", [])
    report = state["exit_report"]

    export_csv(scope, paths["scope_csv"])
    export_json(scope, paths["scope_json"])
    export_csv(stp, paths["stp_csv"])
    export_xlsx(stp, paths["stp_xlsx"])
    export_text(
        "\n\n".join(script.script for script in scripts) + "\n",
        paths["scripts"],
    )
    export_text(_render_exit_report(report), paths["report_md"])
    export_json(report, paths["report_json"])
    return {key: str(path) for key, path in paths.items()}


def run_full_workflow(
    settings: Settings | None = None,
    vector_store: QdrantVectorStore | None = None,
    embedding_provider: EmbeddingProvider | None = None,
    create_samples: bool = True,
    ingest_documents: bool = True,
) -> dict[str, Any]:
    settings = settings or get_settings()
    provider = embedding_provider or EmbeddingProvider(settings=settings)
    store = vector_store or QdrantVectorStore(settings=settings)

    created = create_sample_data(settings=settings) if create_samples else {}
    ingestion = (
        run_ingestion(settings=settings, vector_store=store, embedding_provider=provider)
        if ingest_documents
        else None
    )

    query = (
        "telecom rating validation for voice SMS data bundles exhaustion inactive "
        "expired unsupported country missing balance rounding"
    )
    retrieved_context = retrieve_context(
        query=query,
        top_k=8,
        embedding_provider=provider,
        vector_store=store,
    )

    request_id = f"rv-{uuid.uuid4().hex[:8]}"
    graph = build_workflow_graph()
    initial_state: WorkflowState = {
        "request_id": request_id,
        "retrieved_context": retrieved_context,
        "errors": [],
        "status": "started",
        "mock_results_path": str(settings.input_dir / "mock_execution_results.csv"),
    }
    final_state: WorkflowState = graph.invoke(initial_state)
    output_files = _export_outputs(final_state, settings.output_dir)

    return {
        "request_id": request_id,
        "status": final_state.get("status"),
        "sample_data": created,
        "ingestion": ingestion.model_dump() if ingestion else None,
        "retrieved_chunks": len(retrieved_context),
        "scope_test_cases": len(final_state.get("scope_test_cases", [])),
        "stp_test_cases": len(final_state.get("stp_test_cases", [])),
        "generated_scripts": len(final_state.get("generated_scripts", [])),
        "exit_report": final_state["exit_report"].model_dump(),
        "output_files": output_files,
    }


def list_output_files(settings: Settings | None = None) -> list[dict[str, Any]]:
    settings = settings or get_settings()
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    files = []
    for path in sorted(settings.output_dir.iterdir()):
        if path.is_file() and not path.name.startswith("."):
            files.append(
                {
                    "name": path.name,
                    "path": str(path),
                    "size_bytes": path.stat().st_size,
                }
            )
    return files
