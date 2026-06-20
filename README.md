# Rating Validator - Agentic AI POC for Telecom Charging Test Validation

Rating Validator is a local Proof of Concept that automates telecom charging
test validation from requirement documents. It creates sample HLD, LLD, and
rating-rule documents, indexes them in Qdrant, retrieves relevant context with
RAG, runs a LangGraph multi-agent workflow, and generates QA-ready outputs.

The POC runs in **Mock Mode** without an OpenAI API key. It can also run in
**OpenAI Mode** using OpenAI embeddings.

## Business Problem

Telecom QA teams often validate charging manually:

1. Read HLD, LLD, and rating documents.
2. Identify voice, SMS, data, bundle, edge, and negative scenarios.
3. Prepare STP test cases.
4. Create RTE-style execution scripts.
5. Compare expected and actual charging results.
6. Prepare an exit report for release sign-off.

This POC automates that workflow while keeping every generated artifact visible
as CSV, Excel, text, Markdown, or JSON.

## What It Does

- Creates realistic telecom requirement documents.
- Chunks and indexes documents into Qdrant.
- Supports embedded local Qdrant, in-memory Qdrant, and Docker/server Qdrant.
- Uses deterministic Mock Mode by default.
- Optionally uses OpenAI embeddings with `text-embedding-3-small`.
- Retrieves requirement context with RAG.
- Runs a sequential LangGraph agent workflow.
- Generates scope scenarios, STP test cases, mock RTE scripts, and an exit report.
- Exposes the main workflow through FastAPI.

## Architecture

```text
                                  +----------------------+
                                  |      FastAPI API      |
                                  | /health /workflow/... |
                                  +----------+-----------+
                                             |
                                             v
+------------------+     +------------------+     +------------------+
| Sample Documents | --> | Ingestion Service| --> | Qdrant Vector DB |
| HLD / LLD / Rules|     | Load/Chunk/Embed |     | rating_validator |
+------------------+     +------------------+     +---------+--------+
                                                        |
                                                        v
                                             +----------------------+
                                             |    RAG Retriever     |
                                             | chunks + metadata    |
                                             +----------+-----------+
                                                        |
                                                        v
                           +----------------------------+----------------------------+
                           |                  LangGraph Workflow                     |
                           | Scoping -> STP -> Scripting -> Execution Analysis       |
                           +----------------------------+----------------------------+
                                                        |
                                                        v
                           +--------------------------------------------------------+
                           | data/output/                                           |
                           | scope CSV/JSON, STP CSV/XLSX, scripts TXT, reports    |
                           +--------------------------------------------------------+
```

## End-to-End Workflow

```text
create_sample_data.py
        |
        v
data/sample_docs/*.md + data/input/mock_execution_results.csv
        |
        v
run_ingestion.py
        |
        v
Document Loader -> Chunker -> Embedding Provider -> Qdrant
        |
        v
RAG retrieval
        |
        v
Scoping Agent
        |
        v
STP Agent
        |
        v
Scripting Agent
        |
        v
Execution Analysis Agent
        |
        v
Generated QA outputs under data/output/
```

## Key Modules

```text
app/main.py                     FastAPI application
app/config.py                   Environment and path settings
app/api/                        Thin API route modules
app/core/document_loader.py     Markdown/text document loading
app/core/chunker.py             Requirement chunking and metadata extraction
app/core/embeddings.py          Mock and OpenAI embedding providers
app/core/vector_store.py        Qdrant client wrapper
app/core/retriever.py           RAG retrieval function
app/core/exporters.py           CSV, XLSX, JSON, TXT export helpers
app/agents/graph.py             LangGraph workflow definition
app/agents/scoping_agent.py     Telecom QA scenario generation
app/agents/stp_agent.py         STP test-case generation
app/agents/scripting_agent.py   Mock RTE script generation
app/agents/execution_analysis_agent.py  Expected-vs-actual analysis
app/services/                   Business workflow services
app/schemas/                    Pydantic models
scripts/                        CLI and smoke-test scripts
tests/                          Pytest coverage
docs/                           Setup, architecture, workflow, demo, Qdrant docs
```

## Folder Structure

```text
.
├── app/
│   ├── api/
│   ├── agents/
│   ├── core/
│   ├── schemas/
│   └── services/
├── data/
│   ├── sample_docs/
│   ├── input/
│   ├── output/
│   └── qdrant/        # created in local Qdrant mode, ignored by git
├── docs/
├── scripts/
├── tests/
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── pyproject.toml
```

## Important Documents

- [docs/SETUP.md](docs/SETUP.md): detailed setup instructions
- [docs/WORKFLOW.md](docs/WORKFLOW.md): workflow explanation
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): architecture details
- [docs/QDRANT.md](docs/QDRANT.md): Qdrant local, memory, and Docker modes
- [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md): demo steps and talk track

## Requirements

- Python 3.11+
- `pip`
- Optional: Docker Desktop or Docker Engine, only if using Qdrant server mode
- Optional: OpenAI API key, only if using OpenAI Mode

## Setup: Without Docker, Recommended

This is the easiest local path. It uses embedded local Qdrant through
`qdrant-client` and stores vectors under `data/qdrant/`.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Windows activation:

```powershell
.venv\Scripts\activate
```

Confirm `.env` contains:

```env
AI_PROVIDER=mock
QDRANT_MODE=local
QDRANT_PATH=data/qdrant
QDRANT_COLLECTION=rating_validator_docs
```

Run the full local workflow:

```bash
python scripts/create_sample_data.py
python scripts/run_ingestion.py
python scripts/run_full_workflow.py
```

## Setup: With Docker Compose Qdrant

Use this if you want Qdrant as a standalone local server.

Start Qdrant:

```bash
docker compose up -d qdrant
```

Set `.env`:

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
```

Check Docker:

```bash
docker compose ps
```

Stop Qdrant:

```bash
docker compose down
```

Limitation: Docker mode requires a running Docker daemon. If Docker is not
available, use `QDRANT_MODE=local`.

## Dockerfile

The repository also includes a `Dockerfile` for running the FastAPI app in a
container. The provided `docker-compose.yml` currently defines the Qdrant service
only. For the simplest demo, run the Python app directly and use either local
Qdrant mode or Docker Compose Qdrant.

## Mock Mode

Mock Mode is the default and requires no OpenAI API key:

```env
AI_PROVIDER=mock
OPENAI_API_KEY=
MOCK_EMBEDDING_DIM=384
```

Mock Mode uses:

- deterministic mock embeddings
- deterministic agent outputs
- Qdrant for vector storage and retrieval

Quick test:

```bash
AI_PROVIDER=mock OPENAI_API_KEY= python scripts/run_full_workflow.py
```

## OpenAI Mode

OpenAI Mode uses OpenAI embeddings for ingestion and RAG retrieval. Agent outputs
remain deterministic so demos are repeatable.

Set `.env`:

```env
AI_PROVIDER=openai
OPENAI_API_KEY=your_key_here
OPENAI_CHAT_MODEL=gpt-4o
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
QDRANT_MODE=local
QDRANT_COLLECTION=rating_validator_docs
```

Do not commit `.env`. It is ignored by git.

Run the OpenAI workflow smoke test:

```bash
python scripts/smoke_test_openai_mode.py
```

This script verifies:

- OpenAI environment configuration
- API key presence without printing the key
- Qdrant collection creation
- OpenAI embedding dimension
- document ingestion
- RAG retrieval queries
- full LangGraph workflow
- generated output file quality

## FastAPI

Start the API:

```bash
uvicorn app.main:app --reload
```

Required endpoints:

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

OpenAI API endpoint smoke test:

```bash
uvicorn app.main:app --reload
python scripts/smoke_test_api_openai_mode.py
```

Run the API smoke script only after the server is already running.

## CLI Commands

```bash
python scripts/create_sample_data.py
python scripts/run_ingestion.py
python scripts/run_full_workflow.py
python scripts/reset_qdrant.py
python scripts/smoke_test_openai_mode.py
python scripts/smoke_test_api_openai_mode.py
```

## Generated Input Files

Sample data is generated under:

```text
data/sample_docs/hld_rating_validator.md
data/sample_docs/lld_voice_sms_data_rating.md
data/sample_docs/rating_rules.md
data/input/mock_execution_results.csv
```

## Generated Output Files

The full workflow creates:

```text
data/output/generated_scope.csv
data/output/generated_scope.json
data/output/generated_stp.csv
data/output/generated_stp.xlsx
data/output/generated_scripts.txt
data/output/exit_report.md
data/output/exit_report.json
```

Expected demo result:

```text
Total test cases: 18
Passed: 16
Failed: 2
Exit decision: Not ready for sign-off.
```

The two failures are intentional mock execution mismatches used to demonstrate
exit-report analysis.

## Testing

Run unit and workflow tests:

```bash
pytest
```

If your default `python` is not Python 3.11+, use your Python 3.11 command, for
example:

```bash
PYENV_VERSION=3.11.9 python -m pytest
```

Compile/import check:

```bash
python -m compileall -q app scripts tests
```

## Final Demo Script

For a clean local demo without Docker:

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

Then open:

```text
http://127.0.0.1:8000/docs
```

Show these files:

```text
data/sample_docs/rating_rules.md
data/output/generated_stp.xlsx
data/output/generated_scripts.txt
data/output/exit_report.md
```

## Troubleshooting

- If Docker Qdrant fails, confirm Docker is running or switch to
  `QDRANT_MODE=local`.
- If local Qdrant storage becomes inconsistent, delete `data/qdrant/` and rerun
  ingestion.
- If switching between Mock Mode and OpenAI Mode, ingestion recreates the Qdrant
  collection when vector size changes.
- If OpenAI Mode fails, check that `OPENAI_API_KEY` is present in `.env` and is
  not a placeholder. The smoke script will not print the key.
- If scripts cannot import `app`, run commands from the repository root.
