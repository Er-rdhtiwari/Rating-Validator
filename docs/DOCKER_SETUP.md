# Docker Setup and End-to-End Testing

This guide explains how to use Docker with the Rating Validator POC and how to
run end-to-end checks after setup.

The current repository has two Docker pieces:

- `docker-compose.yml` starts Qdrant only.
- `Dockerfile` builds the FastAPI app image.

For most demos, the easiest Docker path is to run Qdrant with Docker Compose
and run the Python app directly on your machine. A full app-container flow is
also included below.

## Prerequisites

- Docker Desktop or Docker Engine
- Docker Compose v2, available as `docker compose`
- Python 3.11+, if running the app directly
- `pip`, if running the app directly
- Optional: OpenAI API key, only for OpenAI Mode

Do not commit `.env`. Also be careful when building Docker images: the current
`Dockerfile` uses `COPY . .`, so a local `.env` can enter the image build
context unless you add a `.dockerignore` or build from a sanitized checkout.

## Ports

```text
6333  Qdrant HTTP API
6334  Qdrant gRPC API
8000  Rating Validator FastAPI app
```

If any of these ports are already in use, stop the conflicting service or edit
the Docker/command configuration before running the demo.

## Option A: Docker Compose Qdrant + Local Python App

Use this when you want Docker only for Qdrant and want to run scripts or FastAPI
from your local Python environment.

### 1. Create Python Environment

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Start Qdrant

```bash
docker compose up -d qdrant
docker compose ps
```

Optional API check:

```bash
curl http://127.0.0.1:6333/collections
```

The response should be JSON from Qdrant. It is fine if the collection list is
empty before ingestion.

### 3. Run CLI End-to-End Workflow

Use Mock Mode first. It does not need an OpenAI API key.

```bash
AI_PROVIDER=mock \
QDRANT_MODE=server \
QDRANT_HOST=localhost \
QDRANT_PORT=6333 \
QDRANT_COLLECTION=rating_validator_docs \
python scripts/create_sample_data.py
```

```bash
AI_PROVIDER=mock \
QDRANT_MODE=server \
QDRANT_HOST=localhost \
QDRANT_PORT=6333 \
QDRANT_COLLECTION=rating_validator_docs \
python scripts/run_ingestion.py
```

```bash
AI_PROVIDER=mock \
QDRANT_MODE=server \
QDRANT_HOST=localhost \
QDRANT_PORT=6333 \
QDRANT_COLLECTION=rating_validator_docs \
python scripts/run_full_workflow.py
```

Expected result summary:

```text
status: completed
scope test cases: 18
STP test cases: 18
failed cases: 2
exit decision: Not ready for sign-off.
```

Generated files:

```text
data/output/generated_scope.csv
data/output/generated_scope.json
data/output/generated_stp.csv
data/output/generated_stp.xlsx
data/output/generated_scripts.txt
data/output/exit_report.md
data/output/exit_report.json
```

### 4. Run API End-to-End Workflow

Start FastAPI against the Docker Qdrant server:

```bash
AI_PROVIDER=mock \
QDRANT_MODE=server \
QDRANT_HOST=localhost \
QDRANT_PORT=6333 \
QDRANT_COLLECTION=rating_validator_docs \
uvicorn app.main:app --reload
```

In another terminal, call the API:

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/sample-data/create
curl -X POST http://127.0.0.1:8000/documents/index
curl -X POST http://127.0.0.1:8000/workflow/run-full
curl http://127.0.0.1:8000/outputs
```

Open the interactive API docs:

```text
http://127.0.0.1:8000/docs
```

### 5. Run Local Tests

Unit and workflow tests do not require Docker server mode. Use in-memory Qdrant
for fast test execution:

```bash
AI_PROVIDER=mock QDRANT_MODE=memory python -m pytest -q
```

Compile/import check:

```bash
python -m compileall -q app scripts tests
```

## Option B: App Docker Image + Docker Compose Qdrant

Use this when you want the FastAPI app itself to run in Docker.

### 1. Start Qdrant

```bash
docker compose up -d qdrant
docker compose ps
```

### 2. Build The App Image

```bash
docker build -t rating-validator .
```

### 3. Run The App Container

On macOS and Windows:

```bash
docker run --rm --name rating-validator-api \
  -p 8000:8000 \
  -v "$PWD/data/sample_docs:/app/data/sample_docs" \
  -v "$PWD/data/input:/app/data/input" \
  -v "$PWD/data/output:/app/data/output" \
  -e AI_PROVIDER=mock \
  -e QDRANT_MODE=server \
  -e QDRANT_HOST=host.docker.internal \
  -e QDRANT_PORT=6333 \
  -e QDRANT_COLLECTION=rating_validator_docs \
  rating-validator
```

On Linux, add the host gateway mapping:

```bash
docker run --rm --name rating-validator-api \
  --add-host=host.docker.internal:host-gateway \
  -p 8000:8000 \
  -v "$PWD/data/sample_docs:/app/data/sample_docs" \
  -v "$PWD/data/input:/app/data/input" \
  -v "$PWD/data/output:/app/data/output" \
  -e AI_PROVIDER=mock \
  -e QDRANT_MODE=server \
  -e QDRANT_HOST=host.docker.internal \
  -e QDRANT_PORT=6333 \
  -e QDRANT_COLLECTION=rating_validator_docs \
  rating-validator
```

The volume mounts make generated files visible on the host under `data/output/`.
Without those mounts, output files are created inside the container filesystem
and disappear when the container exits.

### 4. API End-to-End Test

In another terminal:

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/sample-data/create
curl -X POST http://127.0.0.1:8000/documents/index
curl -X POST http://127.0.0.1:8000/workflow/run-full
curl http://127.0.0.1:8000/outputs
```

Check the report:

```bash
sed -n '1,120p' data/output/exit_report.md
```

Expected report values:

```text
Total test cases: 18
Passed count: 16
Failed count: 2
Exit decision: Not ready for sign-off.
```

### 5. Run Tests Inside The App Image

```bash
docker run --rm \
  -e AI_PROVIDER=mock \
  -e QDRANT_MODE=memory \
  rating-validator \
  python -m pytest -q
```

Compile/import check inside the image:

```bash
docker run --rm rating-validator python -m compileall -q app scripts tests
```

## OpenAI Mode With Docker Qdrant

OpenAI Mode uses OpenAI embeddings for document ingestion and retrieval. The
agent outputs remain deterministic.

Set `OPENAI_API_KEY` in your shell without printing it:

```bash
export OPENAI_API_KEY="your_key_here"
```

Run the OpenAI smoke test against Docker Compose Qdrant:

```bash
AI_PROVIDER=openai \
OPENAI_API_KEY="$OPENAI_API_KEY" \
QDRANT_MODE=server \
QDRANT_HOST=localhost \
QDRANT_PORT=6333 \
QDRANT_COLLECTION=rating_validator_docs \
python scripts/smoke_test_openai_mode.py
```

To test API endpoints in OpenAI Mode:

```bash
AI_PROVIDER=openai \
OPENAI_API_KEY="$OPENAI_API_KEY" \
QDRANT_MODE=server \
QDRANT_HOST=localhost \
QDRANT_PORT=6333 \
QDRANT_COLLECTION=rating_validator_docs \
uvicorn app.main:app --reload
```

In another terminal:

```bash
AI_PROVIDER=openai \
OPENAI_API_KEY="$OPENAI_API_KEY" \
QDRANT_MODE=server \
QDRANT_HOST=localhost \
QDRANT_PORT=6333 \
QDRANT_COLLECTION=rating_validator_docs \
python scripts/smoke_test_api_openai_mode.py
```

## Reset and Cleanup

Delete the configured Qdrant collection:

```bash
AI_PROVIDER=mock \
QDRANT_MODE=server \
QDRANT_HOST=localhost \
QDRANT_PORT=6333 \
QDRANT_COLLECTION=rating_validator_docs \
python scripts/reset_qdrant.py
```

Stop Qdrant:

```bash
docker compose down
```

Stop Qdrant and remove its persisted Docker volume:

```bash
docker compose down -v
```

Stop the app container if it is running in another terminal:

```bash
docker rm -f rating-validator-api
```

Remove generated output files:

```bash
rm -f data/output/generated_scope.csv \
  data/output/generated_scope.json \
  data/output/generated_stp.csv \
  data/output/generated_stp.xlsx \
  data/output/generated_scripts.txt \
  data/output/exit_report.md \
  data/output/exit_report.json
```

## Troubleshooting

- If `docker compose up -d qdrant` fails, confirm Docker Desktop or Docker
  Engine is running.
- If the app cannot reach Qdrant in server mode, check `QDRANT_HOST`,
  `QDRANT_PORT`, and `curl http://127.0.0.1:6333/collections`.
- If the app container cannot reach Qdrant on Linux, add
  `--add-host=host.docker.internal:host-gateway` to `docker run`.
- If port `8000` is busy, run the app on another host port, for example
  `-p 8001:8000`, then call `http://127.0.0.1:8001`.
- If output files do not appear on the host while using the app container,
  confirm the `data/output` volume mount is present.
- If switching between Mock Mode and OpenAI Mode, rerun ingestion because
  embedding dimensions can differ.
- If Docker is unavailable, use local embedded Qdrant with `QDRANT_MODE=local`
  instead of server mode.
