from typing import TypedDict

from app.schemas.documents import RetrievedChunk
from app.schemas.reports import ExecutionResult, ExitReport
from app.schemas.testcases import GeneratedScript, STPTestCase, ScopeTestCase


class WorkflowState(TypedDict, total=False):
    request_id: str
    retrieved_context: list[RetrievedChunk]
    scope_test_cases: list[ScopeTestCase]
    stp_test_cases: list[STPTestCase]
    generated_scripts: list[GeneratedScript]
    execution_results: list[ExecutionResult]
    exit_report: ExitReport
    errors: list[str]
    status: str
    mock_results_path: str
