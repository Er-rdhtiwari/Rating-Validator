# Setup

## Prerequisites

- Python 3.11 or later
- Docker Desktop or Docker Engine, optional for Qdrant server mode
- Git-compatible shell

## Virtual Environment

macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Environment Variables

```bash
cp .env.example .env
```

Default values run the POC in Mock Mode:

```env
AI_PROVIDER=mock
QDRANT_MODE=local
QDRANT_PATH=data/qdrant
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION=rating_validator_docs
MOCK_EMBEDDING_DIM=384
```

## Qdrant Mode

The default mode is embedded local Qdrant:

```env
QDRANT_MODE=local
QDRANT_PATH=data/qdrant
```

This mode is easiest to test. It uses `qdrant-client` directly and does not need
Docker or a separate Qdrant server.

Use Docker/server mode only when you want a standalone Qdrant service:

```bash
docker compose up -d qdrant
```

Check the container:

```bash
docker compose ps
```

Then set:

```env
QDRANT_MODE=server
QDRANT_HOST=localhost
QDRANT_PORT=6333
```

See `docs/QDRANT.md` for all supported Qdrant modes and troubleshooting.

## Run the POC

```bash
python scripts/create_sample_data.py
python scripts/run_ingestion.py
python scripts/run_full_workflow.py
```

Start FastAPI:

```bash
uvicorn app.main:app --reload
```

## OpenAI Mode Smoke Tests

After setting `AI_PROVIDER=openai` and `OPENAI_API_KEY` in `.env`, run:

```bash
python scripts/smoke_test_openai_mode.py
```

To test API endpoints in OpenAI Mode, start FastAPI and run:

```bash
uvicorn app.main:app --reload
python scripts/smoke_test_api_openai_mode.py
```

## Troubleshooting

- If embedded local Qdrant fails, delete `data/qdrant/` and rerun ingestion.
- If server mode fails, confirm Qdrant is running on `localhost:6333`.
- If vector size changes, run `python scripts/reset_qdrant.py` and ingest again.
- If `.env` is missing, copy it from `.env.example`.
- If imports fail from scripts, run commands from the repository root.
- Mock Mode does not require `OPENAI_API_KEY`.
