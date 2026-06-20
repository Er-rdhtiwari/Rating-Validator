# Demo Guide

## Exact Demo Steps

1. Confirm `.env` uses embedded local Qdrant:

   ```env
   QDRANT_MODE=local
   QDRANT_PATH=data/qdrant
   ```

2. Create sample telecom documents:

   ```bash
   python scripts/create_sample_data.py
   ```

3. Show the generated files:

   - `data/sample_docs/hld_rating_validator.md`
   - `data/sample_docs/lld_voice_sms_data_rating.md`
   - `data/sample_docs/rating_rules.md`
   - `data/input/mock_execution_results.csv`

4. Index the documents:

   ```bash
   python scripts/run_ingestion.py
   ```

5. Run the full workflow:

   ```bash
   python scripts/run_full_workflow.py
   ```

6. Show the outputs:

   - `data/output/generated_scope.csv`
   - `data/output/generated_stp.xlsx`
   - `data/output/generated_scripts.txt`
   - `data/output/exit_report.md`

7. Start the API:

   ```bash
   uvicorn app.main:app --reload
   ```

8. Call API endpoints:

   ```bash
   curl http://127.0.0.1:8000/health
   curl -X POST http://127.0.0.1:8000/workflow/run-full
   curl http://127.0.0.1:8000/outputs
   ```

## Demo Talk Track

- The POC starts from telecom requirement documents, not manually authored test
  cases.
- Qdrant provides the RAG knowledge store for HLD, LLD, and rating-rule chunks.
- LangGraph coordinates four role-based agents.
- Mock Mode makes the demo repeatable and independent of API keys.
- The exit report highlights both execution defects and human review items.

## What to Emphasize

- Voice, SMS, and data coverage
- Bundle active, inactive, expired, exhausted, and out-of-bundle handling
- Negative cases such as unsupported country pair and missing balance
- Generated STP and scripts are plain files that QA teams can inspect
- The API endpoint can run the entire process with one call
