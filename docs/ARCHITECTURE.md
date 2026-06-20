# Architecture

## Components

```text
            FastAPI
               |
               v
        Workflow Service
          /     |      \
         v      v       v
 Sample Data  Ingestion  LangGraph Agents
                |              |
                v              v
           Qdrant RAG     Output Exporters
```

## FastAPI

FastAPI keeps HTTP routes thin. Route modules call service functions:

- `routes_health.py`
- `routes_documents.py`
- `routes_workflow.py`
- `routes_outputs.py`

## Qdrant and RAG

Qdrant stores document chunk embeddings in collection `rating_validator_docs`.
The retriever embeds a query, searches Qdrant, and returns chunk text, metadata,
and score. Agents receive this retrieved context before generating outputs.

The default configuration uses embedded local Qdrant through `qdrant-client`
with on-disk storage at `data/qdrant/`. Docker/server mode is still available by
setting `QDRANT_MODE=server`.

Detailed Qdrant setup options are documented in `docs/QDRANT.md`.

## LangGraph Agents

The workflow is a sequential LangGraph:

```text
Scoping Agent
    |
STP Agent
    |
Scripting Agent
    |
Execution Analysis Agent
```

Shared state includes request ID, retrieved context, scope cases, STP cases,
generated scripts, execution results, exit report, errors, and status.

## Output Generation

Exporters write:

- Scope output as CSV and JSON
- STP output as CSV and XLSX
- Mock RTE scripts as TXT
- Exit report as Markdown and JSON

## Modes

Mock Mode is deterministic and requires no OpenAI key. OpenAI Mode can be
enabled by setting `AI_PROVIDER=openai` and providing `OPENAI_API_KEY`; embeddings
then use the configured OpenAI embedding model.
