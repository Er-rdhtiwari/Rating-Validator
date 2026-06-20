from fastapi import APIRouter

from app.services.workflow_service import run_full_workflow

router = APIRouter()


@router.post("/workflow/run-full")
def run_workflow() -> dict[str, object]:
    return run_full_workflow()

