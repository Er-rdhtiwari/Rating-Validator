from app.agents.state import WorkflowState
from app.schemas.testcases import ScopeTestCase


def run_scoping_agent(state: WorkflowState) -> WorkflowState:
    context = state.get("retrieved_context", [])
    needs_review = not bool(context)

    scenarios = [
        ("TC_001", "Voice UK to India without bundle for one minute", "VOICE", "UK", "India", "Zone 1", "NONE", "NONE", "60 seconds", "Charge 0.50 GBP for one billed minute", "Rating Rules - Voice UK India Tariff", 0.96, False),
        ("TC_002", "Voice UK to India rounding at 61 seconds", "VOICE", "UK", "India", "Zone 1", "NONE", "NONE", "61 seconds", "Round up to 2 minutes and charge 1.00 GBP", "Rating Rules - Edge Rules", 0.95, False),
        ("TC_003", "VOICE100 active bundle within allowance", "VOICE", "UK", "India", "Zone 1", "VOICE100", "ACTIVE", "60 seconds", "Use free allowance and charge 0.00 GBP", "LLD - Voice Bundle Handling", 0.96, False),
        ("TC_004", "VOICE100 exhausted bundle out-of-bundle call", "VOICE", "UK", "India", "Zone 1", "VOICE100", "EXHAUSTED", "120 seconds", "Apply standard charge of 1.00 GBP", "Rating Rules - Voice UK India Tariff", 0.94, False),
        ("TC_005", "VOICE100 inactive bundle ignored", "VOICE", "UK", "India", "Zone 1", "VOICE100", "INACTIVE", "60 seconds", "Ignore bundle and charge 0.50 GBP", "LLD - Voice Bundle Handling", 0.94, False),
        ("TC_006", "VOICE100 expired bundle ignored", "VOICE", "UK", "India", "Zone 1", "VOICE100", "EXPIRED", "60 seconds", "Ignore expired bundle and charge 0.50 GBP", "LLD - Voice Bundle Handling", 0.94, False),
        ("TC_007", "Unsupported voice country pair", "VOICE", "UK", "Brazil", None, "NONE", "NONE", "60 seconds", "Reject unsupported tariff and flag human review", "LLD - Negative Handling", 0.86, True),
        ("TC_008", "SMS Japan to China without bundle", "SMS", "Japan", "China", "Zone 2", "NONE", "NONE", "1 SMS", "Charge 0.20 GBP", "Rating Rules - SMS Japan China Tariff", 0.96, False),
        ("TC_009", "SMS50 active bundle within allowance", "SMS", "Japan", "China", "Zone 2", "SMS50", "ACTIVE", "1 SMS", "Use SMS allowance and charge 0.00 GBP", "LLD - SMS Processing", 0.96, False),
        ("TC_010", "SMS50 exhausted bundle out-of-bundle messages", "SMS", "Japan", "China", "Zone 2", "SMS50", "EXHAUSTED", "5 SMS", "Apply standard SMS charge of 1.00 GBP", "Rating Rules - SMS Japan China Tariff", 0.94, False),
        ("TC_011", "SMS50 inactive bundle ignored", "SMS", "Japan", "China", "Zone 2", "SMS50", "INACTIVE", "2 SMS", "Ignore bundle and charge 0.40 GBP", "LLD - SMS Processing", 0.94, False),
        ("TC_012", "SMS50 expired bundle ignored", "SMS", "Japan", "China", "Zone 2", "SMS50", "EXPIRED", "1 SMS", "Ignore expired bundle and charge 0.20 GBP", "LLD - SMS Processing", 0.94, False),
        ("TC_013", "Zone 2 data without bundle", "DATA", "Japan", None, "Zone 2", "NONE", "NONE", "1024 MB", "Charge 2.00 GBP per GB", "Rating Rules - Data Zone 2 Tariff", 0.96, False),
        ("TC_014", "DATA1GB active bundle within allowance", "DATA", "China", None, "Zone 2", "DATA1GB", "ACTIVE", "1024 MB", "Use free 1 GB allowance and charge 0.00 GBP", "LLD - Data Processing", 0.96, False),
        ("TC_015", "DATA1GB active bundle partially exhausted", "DATA", "Singapore", None, "Zone 2", "DATA1GB", "ACTIVE", "1536 MB", "Charge 1.00 GBP for 512 MB out-of-bundle", "Rating Rules - Data Zone 2 Tariff", 0.90, False),
        ("TC_016", "DATA1GB expired bundle ignored", "DATA", "Japan", None, "Zone 2", "DATA1GB", "EXPIRED", "1024 MB", "Ignore expired bundle and charge 2.00 GBP", "LLD - Data Processing", 0.94, False),
        ("TC_017", "Missing balance negative scenario", "VOICE", "UK", "India", "Zone 1", "NONE", "NONE", "60 seconds", "Reject transaction before charging", "LLD - Negative Handling", 0.88, True),
        ("TC_018", "Unsupported data zone country", "DATA", "Brazil", None, None, "NONE", "NONE", "1024 MB", "Reject unsupported zone and flag human review", "LLD - Negative Handling", 0.84, True),
    ]

    scope_test_cases = [
        ScopeTestCase(
            test_case_id=row[0],
            scenario_title=row[1],
            service_type=row[2],
            source_country=row[3],
            destination_country=row[4],
            zone=row[5],
            bundle_name=row[6],
            bundle_status=row[7],
            usage_quantity=row[8],
            expected_behavior=row[9],
            requirement_reference=row[10],
            confidence=row[11],
            needs_human_review=bool(row[12] or needs_review),
        )
        for row in scenarios
    ]

    return {
        **state,
        "scope_test_cases": scope_test_cases,
        "status": "scoped",
    }

