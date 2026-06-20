# Workflow

## End-to-End Flow

```text
Sample Documents
      |
      v
Document Loader -> Chunker -> Embeddings -> Qdrant
                                      |
                                      v
                              RAG Retriever
                                      |
                                      v
Scoping Agent -> STP Agent -> Scripting Agent -> Execution Analysis Agent
      |             |              |                    |
      v             v              v                    v
 scope CSV/JSON   STP CSV/XLSX   scripts TXT       exit report MD/JSON
```

## Steps

1. `create_sample_data.py` creates realistic HLD, LLD, rating rule documents,
   and `data/input/mock_execution_results.csv`.
2. `run_ingestion.py` reads markdown files from `data/sample_docs/`.
3. The chunker creates text chunks and metadata such as document type, service,
   country pair, zone, and bundle.
4. The embedding provider creates vectors. Mock Mode uses deterministic vectors.
5. Chunks and embeddings are stored in Qdrant collection `rating_validator_docs`.
6. The retriever searches Qdrant for rating-validation context.
7. The Scoping Agent generates 18 high-level telecom test scenarios.
8. The STP Agent converts scenarios into structured test cases.
9. The Scripting Agent creates mock RTE-style execution scripts.
10. The Execution Analysis Agent compares expected charges against mock actuals.
11. Output files are written under `data/output/`.

## Human Review Handling

Unsupported country pairs, unsupported zones, and missing balance scenarios are
marked as requiring human review. The exit report lists those items separately
from execution failures.

