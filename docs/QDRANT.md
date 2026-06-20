# Qdrant Setup

This POC supports three Qdrant modes. The easiest mode for local testing is
embedded local mode, which does not require Docker.

## Recommended: Local On-Disk Mode

Use this for normal local development and demos:

```env
QDRANT_MODE=local
QDRANT_PATH=data/qdrant
QDRANT_COLLECTION=rating_validator_docs
```

Behavior:

- Uses `qdrant-client` embedded storage.
- Stores vectors on disk under `data/qdrant/`.
- Does not require Docker.
- Works with the standard CLI commands.

Run:

```bash
python scripts/create_sample_data.py
python scripts/run_ingestion.py
python scripts/run_full_workflow.py
```

Reset local vectors:

```bash
python scripts/reset_qdrant.py
```

If local storage becomes inconsistent, delete `data/qdrant/` and rerun
ingestion.

## Test Mode: In-Memory Qdrant

Use this for fast tests or temporary checks:

```env
QDRANT_MODE=memory
```

Or run a single command with:

```bash
QDRANT_MODE=memory python scripts/run_full_workflow.py
```

Behavior:

- Keeps vectors only in memory.
- Data is lost when the Python process exits.
- Best for pytest and quick validation.

## Optional: Docker Server Mode

Use this when you want a standalone Qdrant server:

```bash
docker compose up -d qdrant
```

Set:

```env
QDRANT_MODE=server
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION=rating_validator_docs
```

Run ingestion:

```bash
python scripts/run_ingestion.py
```

Check the container:

```bash
docker compose ps
```

## Collection Details

Default collection:

```text
rating_validator_docs
```

Mock Mode vector size:

```text
384
```

Distance metric:

```text
Cosine
```

The ingestion flow recreates the collection before indexing documents, which
avoids vector-size mismatch issues during local demos.

## Troubleshooting

- For local mode, confirm `data/qdrant/` is writable.
- For memory mode, remember that vectors disappear after the process exits.
- For server mode, confirm Docker is running and Qdrant is reachable on port
  `6333`.
- If the collection has the wrong vector size, run `python scripts/reset_qdrant.py`
  and ingest again.
