from fastapi import FastAPI

from app.api.routes_documents import router as documents_router
from app.api.routes_health import router as health_router
from app.api.routes_outputs import router as outputs_router
from app.api.routes_workflow import router as workflow_router
from app.logging_config import configure_logging

configure_logging()

app = FastAPI(
    title="Rating Validator - Agentic AI POC",
    description="Telecom charging test validation POC using FastAPI, Qdrant, RAG, and LangGraph.",
    version="0.1.0",
)

app.include_router(health_router)
app.include_router(documents_router)
app.include_router(workflow_router)
app.include_router(outputs_router)
