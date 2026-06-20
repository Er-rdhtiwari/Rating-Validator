from app.agents.state import WorkflowState
from app.schemas.testcases import GeneratedScript


def run_scripting_agent(state: WorkflowState) -> WorkflowState:
    scripts: list[GeneratedScript] = []
    for test_case in state.get("stp_test_cases", []):
        lines = [
            f"CREATE_TEST_CASE {test_case.test_case_id}",
            f"SET_SERVICE_TYPE {test_case.service_type}",
        ]
        if test_case.source_country:
            lines.append(f"SET_SOURCE_COUNTRY {test_case.source_country.upper()}")
        if test_case.destination_country:
            lines.append(f"SET_DESTINATION_COUNTRY {test_case.destination_country.upper()}")
        if test_case.call_duration_seconds:
            lines.append(f"SET_DURATION_SECONDS {test_case.call_duration_seconds}")
        if test_case.sms_count:
            lines.append(f"SET_SMS_COUNT {test_case.sms_count}")
        if test_case.data_usage_mb:
            lines.append(f"SET_DATA_USAGE_MB {test_case.data_usage_mb}")
        if test_case.zone:
            lines.append(f"SET_ZONE {test_case.zone.upper().replace(' ', '_')}")
        lines.extend(
            [
                f"SET_BUNDLE {test_case.bundle_name or 'NONE'}",
                f"SET_BUNDLE_STATUS {test_case.bundle_status or 'NONE'}",
                "EXECUTE_RATING",
                f"ASSERT_EXPECTED_CHARGE {test_case.expected_charge:.2f} {test_case.currency}",
                "END_TEST_CASE",
            ]
        )
        scripts.append(
            GeneratedScript(
                test_case_id=test_case.test_case_id,
                script="\n".join(lines),
            )
        )

    return {
        **state,
        "generated_scripts": scripts,
        "status": "scripts_generated",
    }

