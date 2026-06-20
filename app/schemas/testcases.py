from pydantic import BaseModel, Field


class ScopeTestCase(BaseModel):
    test_case_id: str
    scenario_title: str
    service_type: str
    source_country: str | None = None
    destination_country: str | None = None
    zone: str | None = None
    bundle_name: str | None = None
    bundle_status: str | None = None
    usage_quantity: str
    expected_behavior: str
    requirement_reference: str
    confidence: float = Field(ge=0, le=1)
    needs_human_review: bool = False


class STPTestCase(BaseModel):
    test_case_id: str
    test_scenario: str
    service_type: str
    source_country: str | None = None
    destination_country: str | None = None
    call_duration_seconds: int = 0
    sms_count: int = 0
    data_usage_mb: int = 0
    zone: str | None = None
    bundle_name: str | None = None
    bundle_status: str | None = None
    expected_charge: float
    out_of_bundle_charge: float
    currency: str = "GBP"
    expected_result: str
    requirement_reference: str
    needs_human_review: bool = False


class GeneratedScript(BaseModel):
    test_case_id: str
    script: str

