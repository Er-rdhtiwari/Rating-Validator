from pathlib import Path

import pandas as pd

from app.agents.execution_analysis_agent import run_execution_analysis_agent
from app.agents.scoping_agent import run_scoping_agent
from app.agents.scripting_agent import run_scripting_agent
from app.agents.stp_agent import run_stp_agent


def test_scoping_agent_outputs_required_coverage() -> None:
    state = run_scoping_agent({"request_id": "test", "retrieved_context": []})

    cases = state["scope_test_cases"]
    services = {case.service_type for case in cases}
    titles = " ".join(case.scenario_title.lower() for case in cases)

    assert len(cases) == 18
    assert {"VOICE", "SMS", "DATA"} <= services
    assert "rounding" in titles
    assert any(case.needs_human_review for case in cases)


def test_stp_and_script_generation() -> None:
    scoped = run_scoping_agent({"request_id": "test", "retrieved_context": ["context"]})
    stp_state = run_stp_agent(scoped)
    script_state = run_scripting_agent(stp_state)

    stp_cases = stp_state["stp_test_cases"]
    tc_002 = next(case for case in stp_cases if case.test_case_id == "TC_002")
    tc_015 = next(case for case in stp_cases if case.test_case_id == "TC_015")

    assert tc_002.expected_charge == 1.00
    assert tc_015.expected_charge == 1.00
    assert len(script_state["generated_scripts"]) == len(stp_cases)
    assert "EXECUTE_RATING" in script_state["generated_scripts"][0].script


def test_execution_analysis_detects_failures(tmp_path: Path) -> None:
    scoped = run_scoping_agent({"request_id": "test", "retrieved_context": ["context"]})
    stp_state = run_stp_agent(scoped)
    results_path = tmp_path / "mock_execution_results.csv"
    pd.DataFrame(
        [
            {"test_case_id": case.test_case_id, "expected_charge": case.expected_charge, "actual_charge": case.expected_charge, "currency": "GBP"}
            for case in stp_state["stp_test_cases"]
        ]
    ).assign(
        actual_charge=lambda df: df.apply(
            lambda row: 1.50 if row["test_case_id"] == "TC_004" else row["actual_charge"],
            axis=1,
        )
    ).to_csv(results_path, index=False)

    state = run_execution_analysis_agent({**stp_state, "mock_results_path": str(results_path)})

    report = state["exit_report"]
    assert report.failed_count == 1
    assert report.exit_decision == "Not ready for sign-off."
    assert report.failed_case_details[0].failure_category == "Bundle configuration issue"

