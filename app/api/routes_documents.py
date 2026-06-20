from fastapi import APIRouter

from app.services.ingestion_service import run_ingestion
from app.services.sample_data_service import create_sample_data

router = APIRouter()


@router.post("/sample-data/create")
def create_samples() -> dict[str, object]:
    return {"status": "created", **create_sample_data()}


@router.post("/documents/index")
def index_documents() -> dict[str, object]:
    result = run_ingestion()
    return result.model_dump()

