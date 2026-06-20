import math
import re

from app.agents.state import WorkflowState
from app.schemas.testcases import STPTestCase


def _quantity_number(text: str) -> int:
    match = re.search(r"\d+", text)
    return int(match.group(0)) if match else 0


def _expected_charge(
    service_type: str,
    usage_quantity: str,
    bundle_name: str | None,
    bundle_status: str | None,
    needs_review: bool,
) -> tuple[float, float, str]:
    if needs_review:
        return 0.0, 0.0, "Rejected or requires human review"

    bundle = bundle_name or "NONE"
    status = bundle_status or "NONE"
    quantity = _quantity_number(usage_quantity)

    if service_type == "VOICE":
        minutes = math.ceil(quantity / 60)
        chargeable = 0 if bundle == "VOICE100" and status == "ACTIVE" else minutes
        charge = round(chargeable * 0.50, 2)
        return charge, charge, f"Expected charge {charge:.2f} GBP"

    if service_type == "SMS":
        sms_count = quantity
        chargeable = 0 if bundle == "SMS50" and status == "ACTIVE" else sms_count
        charge = round(chargeable * 0.20, 2)
        return charge, charge, f"Expected charge {charge:.2f} GBP"

    if service_type == "DATA":
        mb = quantity
        free_mb = 1024 if bundle == "DATA1GB" and status == "ACTIVE" else 0
        chargeable_mb = max(mb - free_mb, 0)
        charge = round((chargeable_mb / 1024) * 2.00, 2)
        return charge, charge, f"Expected charge {charge:.2f} GBP"

    return 0.0, 0.0, "Unsupported service type"


def run_stp_agent(state: WorkflowState) -> WorkflowState:
    stp_cases: list[STPTestCase] = []
    for scope in state.get("scope_test_cases", []):
        quantity = _quantity_number(scope.usage_quantity)
        call_duration_seconds = quantity if scope.service_type == "VOICE" else 0
        sms_count = quantity if scope.service_type == "SMS" else 0
        data_usage_mb = quantity if scope.service_type == "DATA" else 0
        expected_charge, out_of_bundle_charge, expected_result = _expected_charge(
            scope.service_type,
            scope.usage_quantity,
            scope.bundle_name,
            scope.bundle_status,
            scope.needs_human_review,
        )

        stp_cases.append(
            STPTestCase(
                test_case_id=scope.test_case_id,
                test_scenario=scope.scenario_title,
                service_type=scope.service_type,
                source_country=scope.source_country,
                destination_country=scope.destination_country,
                call_duration_seconds=call_duration_seconds,
                sms_count=sms_count,
                data_usage_mb=data_usage_mb,
                zone=scope.zone,
                bundle_name=scope.bundle_name,
                bundle_status=scope.bundle_status,
                expected_charge=expected_charge,
                out_of_bundle_charge=out_of_bundle_charge,
                expected_result=expected_result,
                requirement_reference=scope.requirement_reference,
                needs_human_review=scope.needs_human_review,
            )
        )

    return {
        **state,
        "stp_test_cases": stp_cases,
        "status": "stp_generated",
    }
