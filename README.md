# Rating Validator

Rating Validator is a local proof of concept for telecom charging QA. It reads
sample HLD, LLD, and rating-rule documents, indexes them in Qdrant, retrieves
relevant requirement context, runs a deterministic LangGraph workflow, and
exports QA-ready scope, STP, script, and exit-report files.

The project is designed to be demo-friendly:

- It runs in Mock Mode without an OpenAI API key.
- It can use OpenAI embeddings when OpenAI Mode is configured.
- It supports embedded local Qdrant, in-memory Qdrant, and Qdrant server mode.
- It exposes both CLI scripts and FastAPI endpoints.

## Business Problem

Telecom QA teams often validate charging manually:

1. Read HLD, LLD, rating rules, and bundle behavior.
2. Identify voice, SMS, data, bundle, edge, and negative scenarios.
3. Prepare STP test cases.
4. Create RTE-style execution scripts.
5. Compare expected charging against actual execution results.
6. Prepare an exit report for release sign-off.

This POC automates that flow while keeping every generated artifact inspectable
as CSV, Excel, text, Markdown, or JSON.

## What This POC Does

- Creates realistic telecom sample requirement documents.
- Chunks Markdown/text documents and extracts simple metadata.
- Embeds chunks with deterministic mock embeddings or OpenAI embeddings.
- Stores document chunks in Qdrant.
- Retrieves requirement context through a small RAG layer.
- Runs a sequential LangGraph workflow:
  `Scoping -> STP -> Scripting -> Execution Analysis`.
- Exports generated QA artifacts under `data/output/`.
- Provides FastAPI endpoints for health, sample data, ingestion, workflow, and
  output listing.

The current agents are deterministic for repeatable demos. OpenAI Mode changes
the embedding provider used for ingestion and retrieval; the generated scope,
STP, scripts, and report remain deterministic.

## Architecture

```text
                           +-----------------------------+
                           |          FastAPI API         |
                           | /health                     |
                           | /sample-data/create         |
                           | /documents/index            |
                           | /workflow/run-full          |
                           | /outputs                    |
                           +--------------+--------------+
                                          |
                                          v
                           +-----------------------------+
                           |       Workflow Service       |
                           | sample data, ingestion, RAG, |
                           | graph execution, exporters   |
                           +--------------+--------------+
                                          |
            +-----------------------------+-----------------------------+
            |                                                           |
            v                                                           v
+--------------------------+                              +--------------------------+
| Requirement Documents    |                              | Mock Execution Results   |
| HLD / LLD / Rating Rules |                              | data/input/*.csv         |
+-------------+------------+                              +------------+-------------+
              |                                                        |
              v                                                        |
+-------------+------------+                                           |
| Document Loader/Chunker  |                                           |
| metadata extraction      |                                           |
+-------------+------------+                                           |
              |                                                        |
              v                                                        |
+-------------+------------+                                           |
| Embedding Provider       |                                           |
| Mock or OpenAI           |                                           |
+-------------+------------+                                           |
              |                                                        |
              v                                                        |
+-------------+------------+                                           |
| Qdrant Vector Store      |                                           |
| local, memory, or server |                                           |
+-------------+------------+                                           |
              |                                                        |
              v                                                        |
+-------------+------------+                                           |
| RAG Retriever            |                                           |
| relevant requirement     |                                           |
| chunks + metadata        |                                           |
+-------------+------------+                                           |
              |                                                        |
              +-----------------------------+--------------------------+
                                            |
                                            v
                           +-----------------------------+
                           |      LangGraph Workflow      |
                           | Scoping Agent                |
                           | STP Agent                    |
                           | Scripting Agent              |
                           | Execution Analysis Agent     |
                           +--------------+--------------+
                                          |
                                          v
                           +-----------------------------+
                           |        data/output/          |
                           | scope, STP, scripts, reports |
                           +-----------------------------+
```

## End-to-End Workflow

```text
python scripts/create_sample_data.py
        |
        v
data/sample_docs/*.md
data/input/mock_execution_results.csv
        |
        v
python scripts/run_ingestion.py
        |
        v
Document Loader -> Chunker -> Embeddings -> Qdrant
                                            |
                                            v
                                    RAG Retriever
                                            |
                                            v
python scripts/run_full_workflow.py
        |
        v
Scoping Agent -> STP Agent -> Scripting Agent -> Execution Analysis Agent
        |              |              |                    |
        v              v              v                    v
scope CSV/JSON   STP CSV/XLSX   scripts TXT       exit report MD/JSON
```

Expected demo result:

```text
Total test cases: 18
Passed: 16
Failed: 2
Exit decision: Not ready for sign-off.
```

The two failed cases are intentional mock mismatches used to demonstrate
failure analysis.

## Key Modules

```text
app/main.py                              FastAPI application
app/config.py                            Environment and path settings
app/logging_config.py                    Logging setup

app/api/routes_health.py                 GET /health
app/api/routes_documents.py              POST /sample-data/create, /documents/index
app/api/routes_workflow.py               POST /workflow/run-full
app/api/routes_outputs.py                GET /outputs

app/services/sample_data_service.py      Creates sample docs and mock results
app/services/ingestion_service.py        Loads, chunks, embeds, and indexes docs
app/services/workflow_service.py         Runs end-to-end workflow and exports files

app/core/document_loader.py              Markdown/text document loader
app/core/chunker.py                      Chunking and metadata extraction
app/core/embeddings.py                   Mock and OpenAI embedding providers
app/core/vector_store.py                 Qdrant client wrapper
app/core/retriever.py                    RAG retrieval helper
app/core/exporters.py                    CSV, XLSX, JSON, and text exporters

app/agents/graph.py                      LangGraph workflow definition
app/agents/scoping_agent.py              Scope scenario generation
app/agents/stp_agent.py                  STP test-case generation
app/agents/scripting_agent.py            Mock RTE-style script generation
app/agents/execution_analysis_agent.py   Expected-vs-actual analysis

app/schemas/                             Pydantic data models
scripts/                                 CLI and smoke-test scripts
tests/                                   Pytest coverage
docs/                                    Supporting setup and design docs
```

## Folder Structure

```text
.
|-- app/
|   |-- api/
|   |-- agents/
|   |-- core/
|   |-- schemas/
|   |-- services/
|   |-- config.py
|   `-- main.py
|-- data/
|   |-- input/
|   |-- output/
|   |-- sample_docs/
|   `-- qdrant/              # created by local Qdrant mode, ignored by git
|-- docs/
|-- scripts/
|-- tests/
|-- Dockerfile
|-- docker-compose.yml       # Qdrant service only
|-- pyproject.toml
|-- requirements.txt
`-- README.md
```

## Important Documents

- [docs/SETUP.md](docs/SETUP.md): detailed setup notes
- [docs/WORKFLOW.md](docs/WORKFLOW.md): workflow explanation
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): architecture details
- [docs/QDRANT.md](docs/QDRANT.md): Qdrant local, memory, and server modes
- [docs/DOCKER_SETUP.md](docs/DOCKER_SETUP.md): Docker setup and end-to-end testing
- [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md): demo sequence and talk track

## Generated Files

Sample data is created under:

```text
data/sample_docs/hld_rating_validator.md
data/sample_docs/lld_voice_sms_data_rating.md
data/sample_docs/rating_rules.md
data/input/mock_execution_results.csv
```

The full workflow writes:

```text
data/output/generated_scope.csv
data/output/generated_scope.json
data/output/generated_stp.csv
data/output/generated_stp.xlsx
data/output/generated_scripts.txt
data/output/exit_report.md
data/output/exit_report.json
```

`data/output/*` is ignored by git except for `data/output/.gitkeep`.

## Runtime Modes

### Mock Mode

Mock Mode is the default. It does not require an OpenAI API key.

```env
AI_PROVIDER=mock
QDRANT_MODE=local
QDRANT_PATH=data/qdrant
QDRANT_COLLECTION=rating_validator_docs
MOCK_EMBEDDING_DIM=384
```

Mock Mode uses deterministic local embeddings and deterministic agent outputs.
This is the recommended mode for local demos and automated tests.

### OpenAI Mode

OpenAI Mode uses OpenAI embeddings for ingestion and RAG retrieval.

```env
AI_PROVIDER=openai
OPENAI_API_KEY=your_key_here
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
OPENAI_CHAT_MODEL=gpt-4o
QDRANT_MODE=local
QDRANT_COLLECTION=rating_validator_docs
```

In the current codebase, OpenAI Mode affects embeddings only. The LangGraph
agents still produce deterministic outputs so the demo remains repeatable.

Do not commit `.env`. The repository ignores `.env`.

## Qdrant Options

The app supports three Qdrant modes through `QDRANT_MODE`.

### Option 1: Local Embedded Qdrant, No Docker

Recommended for normal local demos:

```env
QDRANT_MODE=local
QDRANT_PATH=data/qdrant
QDRANT_COLLECTION=rating_validator_docs
```

This uses `qdrant-client` embedded storage and writes vectors to `data/qdrant/`.
No Docker daemon or standalone Qdrant server is required.

### Option 2: In-Memory Qdrant

Useful for tests and temporary checks:

```bash
QDRANT_MODE=memory python scripts/run_full_workflow.py
```

Data is lost when the Python process exits.

### Option 3: Qdrant Server With Docker Compose

Use this when you want Qdrant as a standalone local service:

```bash
docker compose up -d qdrant
docker compose ps
```

Configure:

```env
QDRANT_MODE=server
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION=rating_validator_docs
```

Stop it with:

```bash
docker compose down
```

Limitation: `docker-compose.yml` currently starts only Qdrant. It does not start
the FastAPI app. Run the app locally with `uvicorn`, or build/run the app image
from the `Dockerfile` separately.

### Option 4: Existing Local or Remote Qdrant Server

If you already have Qdrant running locally or remotely, set:

```env
QDRANT_MODE=server
QDRANT_HOST=<host>
QDRANT_PORT=<port>
QDRANT_COLLECTION=rating_validator_docs
```

Server mode requires a reachable Qdrant instance. That instance can come from
Docker, a local service, or a remote environment.

## Setup Without Docker

Use this path for the fastest local demo. It uses embedded local Qdrant.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

On Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Confirm your `.env` uses Mock Mode and local Qdrant:

```env
AI_PROVIDER=mock
QDRANT_MODE=local
QDRANT_PATH=data/qdrant
QDRANT_COLLECTION=rating_validator_docs
```

Run the full CLI workflow:

```bash
python scripts/create_sample_data.py
python scripts/run_ingestion.py
python scripts/run_full_workflow.py
```

Start the API:

```bash
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

## Setup With Docker Compose Qdrant

Use this path when you want Qdrant running as a server container but still want
to run the Python app directly on your machine.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
docker compose up -d qdrant
```

Set `.env` for server mode:

```env
AI_PROVIDER=mock
QDRANT_MODE=server
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION=rating_validator_docs
```

Run:

```bash
python scripts/create_sample_data.py
python scripts/run_ingestion.py
python scripts/run_full_workflow.py
uvicorn app.main:app --reload
```

Check Qdrant:

```bash
docker compose ps
```

Stop Qdrant:

```bash
docker compose down
```

## Running The App With Dockerfile

The repository includes a `Dockerfile` for the FastAPI app:

```bash
docker build -t rating-validator .
```

To run the app container against Qdrant from Docker Compose, first start Qdrant:

```bash
docker compose up -d qdrant
```

Then run the app container with server-mode Qdrant settings:

```bash
docker run --rm -p 8000:8000 \
  -e AI_PROVIDER=mock \
  -e QDRANT_MODE=server \
  -e QDRANT_HOST=host.docker.internal \
  -e QDRANT_PORT=6333 \
  -e QDRANT_COLLECTION=rating_validator_docs \
  rating-validator
```

On Linux, `host.docker.internal` may need extra Docker networking setup. A
custom Docker network or a remote Qdrant host is another option.

Important: because the Dockerfile copies the repository into the image, keep
credentials out of build context. Do not build images with a real `.env` file
unless you have added a proper `.dockerignore`.

## FastAPI Endpoints

Start the server:

```bash
uvicorn app.main:app --reload
```

Available endpoints:

```text
GET  /health
POST /sample-data/create
POST /documents/index
POST /workflow/run-full
GET  /outputs
```

Example calls:

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/sample-data/create
curl -X POST http://127.0.0.1:8000/documents/index
curl -X POST http://127.0.0.1:8000/workflow/run-full
curl http://127.0.0.1:8000/outputs
```

Interactive API docs:

```text
http://127.0.0.1:8000/docs
```

## CLI Commands

```bash
python scripts/create_sample_data.py
python scripts/run_ingestion.py
python scripts/run_full_workflow.py
python scripts/reset_qdrant.py
python scripts/smoke_test_openai_mode.py
python scripts/smoke_test_api_openai_mode.py
```

Use `reset_qdrant.py` when you want to delete the configured Qdrant collection
and re-index documents from scratch.

## Testing

Install dependencies first:

```bash
pip install -r requirements.txt
```

Run unit and workflow tests:

```bash
pytest
```

If your default Python is not Python 3.11+, run tests with a Python 3.11
interpreter. For example:

```bash
PYENV_VERSION=3.11.9 python -m pytest
```

Compile/import check:

```bash
python -m compileall -q app scripts tests
```

## OpenAI Mode Smoke Tests

After configuring `.env` with `AI_PROVIDER=openai` and a real
`OPENAI_API_KEY`, run:

```bash
python scripts/smoke_test_openai_mode.py
```

This validates:

- OpenAI Mode environment configuration
- OpenAI embedding calls
- Qdrant collection creation
- RAG retrieval
- Full workflow execution
- Generated output file quality

To test the API endpoints in OpenAI Mode, start FastAPI first:

```bash
uvicorn app.main:app --reload
```

Then run:

```bash
python scripts/smoke_test_api_openai_mode.py
```

## Demo Script

Clean local demo without Docker:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python scripts/create_sample_data.py
python scripts/run_ingestion.py
python scripts/run_full_workflow.py
uvicorn app.main:app --reload
```

Show these files during the demo:

```text
data/sample_docs/rating_rules.md
data/output/generated_scope.csv
data/output/generated_stp.xlsx
data/output/generated_scripts.txt
data/output/exit_report.md
```

Then open:

```text
http://127.0.0.1:8000/docs
```

## Troubleshooting

- If imports fail, run commands from the repository root.
- If local Qdrant storage becomes inconsistent, delete `data/qdrant/` and rerun
  ingestion.
- If switching between Mock Mode and OpenAI Mode, re-ingest documents because
  embedding dimensions can differ.
- If server-mode Qdrant fails, confirm Qdrant is reachable on the configured
  host and port.
- If Docker Compose is unavailable, use `QDRANT_MODE=local`.
- If OpenAI Mode fails, confirm `.env` contains `AI_PROVIDER=openai` and a real
  `OPENAI_API_KEY`.
- Mock Mode does not require `OPENAI_API_KEY`.
