from fastapi import APIRouter

from app.services.workflow_service import list_output_files

router = APIRouter()


@router.get("/outputs")
def outputs() -> dict[str, object]:
    return {"files": list_output_files()}

