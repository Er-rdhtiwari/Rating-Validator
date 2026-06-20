from pathlib import Path

import pandas as pd

from app.agents.state import WorkflowState
from app.config import get_settings
from app.schemas.reports import ExecutionResult, ExitReport


def _category(test_case_id: str, expected: float, actual: float) -> tuple[str | None, str | None]:
    if round(expected, 2) == round(actual, 2):
        return None, None
    if test_case_id in {"TC_004", "TC_016"}:
        return "Bundle configuration issue", "Bundle allowance or expiry state appears misapplied"
    return "Expected charge mismatch", "Rating engine returned a different charge than STP expected"


def _exit_decision(failed: list[ExecutionResult]) -> str:
    if not failed:
        return "Ready for sign-off."
    categories = {item.failure_category for item in failed}
    if categories <= {"Test data issue"}:
        return "Conditionally ready."
    if "Expected charge mismatch" in categories or "Bundle configuration issue" in categories:
        return "Not ready for sign-off."
    return "Human review needed."


def run_execution_analysis_agent(state: WorkflowState) -> WorkflowState:
    mock_results_path = state.get("mock_results_path")
    if mock_results_path:
        results_path = Path(mock_results_path)
    else:
        settings = get_settings()
        results_path = Path(settings.input_dir) / "mock_execution_results.csv"
    if not results_path.exists():
        raise FileNotFoundError(f"Mock execution results not found: {results_path}")

    results_df = pd.read_csv(results_path)
    actual_by_id = {row.test_case_id: row for row in results_df.itertuples(index=False)}
    stp_by_id = {case.test_case_id: case for case in state.get("stp_test_cases", [])}

    execution_results: list[ExecutionResult] = []
    failed: list[ExecutionResult] = []
    human_review_items: list[str] = []

    for test_case in state.get("stp_test_cases", []):
        actual_row = actual_by_id.get(test_case.test_case_id)
        if actual_row is None:
            result = ExecutionResult(
                test_case_id=test_case.test_case_id,
                expected_charge=test_case.expected_charge,
                actual_charge=0.0,
                currency=test_case.currency,
                status="FAIL",
                failure_category="Test data issue",
                likely_root_cause="No mock execution result exists for the test case",
                requirement_reference=test_case.requirement_reference,
            )
        else:
            expected = float(test_case.expected_charge)
            actual = float(actual_row.actual_charge)
            category, root_cause = _category(test_case.test_case_id, expected, actual)
            status = "PASS" if category is None else "FAIL"
            result = ExecutionResult(
                test_case_id=test_case.test_case_id,
                expected_charge=expected,
                actual_charge=actual,
                currency=str(getattr(actual_row, "currency", test_case.currency)),
                status=status,
                failure_category=category,
                likely_root_cause=root_cause,
                requirement_reference=test_case.requirement_reference,
            )
        execution_results.append(result)
        if result.status == "FAIL":
            failed.append(result)
        if test_case.needs_human_review:
            human_review_items.append(
                f"{test_case.test_case_id}: {test_case.test_scenario}"
            )

    for test_case_id in sorted(set(actual_by_id) - set(stp_by_id)):
        human_review_items.append(f"{test_case_id}: mock result has no generated STP case")

    total = len(state.get("stp_test_cases", []))
    passed = total - len(failed)
    report = ExitReport(
        request_id=state.get("request_id", "unknown"),
        total_test_cases=total,
        passed_count=passed,
        failed_count=len(failed),
        pass_percentage=round((passed / total) * 100, 2) if total else 0.0,
        failed_case_details=failed,
        human_review_items=human_review_items,
        exit_decision=_exit_decision(failed),
    )

    return {
        **state,
        "execution_results": execution_results,
        "exit_report": report,
        "status": "completed",
    }
