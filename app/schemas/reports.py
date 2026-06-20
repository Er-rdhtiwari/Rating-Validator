from pydantic import BaseModel, Field


class ExecutionResult(BaseModel):
    test_case_id: str
    expected_charge: float
    actual_charge: float
    currency: str = "GBP"
    status: str
    failure_category: str | None = None
    likely_root_cause: str | None = None
    requirement_reference: str | None = None


class ExitReport(BaseModel):
    request_id: str
    total_test_cases: int
    passed_count: int
    failed_count: int
    pass_percentage: float
    failed_case_details: list[ExecutionResult] = Field(default_factory=list)
    human_review_items: list[str] = Field(default_factory=list)
    exit_decision: str

