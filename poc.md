# Rating Validator - Agentic AI POC for Telecom Charging QA

## Project / Team Name

- **Project:** Rating Validator
- **Domain:** Telecom BSS / charging validation / QA automation
- **Role:** Developer / AI POC Engineer
- **Type:** Local proof of concept for interview/demo discussion

---

## 1. Business Opportunity

Telecom charging systems are business-critical because every voice call, SMS,
data session, bundle allowance, and out-of-bundle event must be rated correctly.
In a typical QA cycle, testers have to read HLD documents, LLD documents, and
rating rules, then manually prepare test scenarios, STP cases, execution
scripts, and exit reports.

The opportunity for this project was to show how an AI-assisted validation
workflow can reduce that manual effort while still keeping QA artifacts
traceable and deterministic.

The goal was not to build a generic chatbot. The goal was to create a
production-style POC that could:

- Read telecom requirement documents.
- Index the requirement knowledge in a vector database.
- Retrieve relevant context for rating validation.
- Generate QA scope, STP cases, mock execution scripts, and an exit report.
- Keep every generated artifact inspectable as CSV, Excel, text, Markdown, or
  JSON.

---

## 2. Business Problem

### Problem 1 - Rating knowledge is spread across multiple documents

Charging validation depends on many inputs:

- HLD business rules
- LLD technical behavior
- Rating rules
- Bundle rules
- Edge and negative scenarios
- Execution results

For this POC, the requirement knowledge includes examples such as UK-to-India
voice rating, Japan-to-China SMS rating, Zone 2 data rating, VOICE100, SMS50,
DATA1GB, inactive bundles, expired bundles, exhausted bundles, unsupported
country pairs, missing balance, and rounding rules.

Manually connecting all of that information into a complete QA plan is slow and
error-prone.

### Problem 2 - Test-case design requires both coverage and correctness

Telecom QA is not only about happy paths. A useful validation pack must cover:

- Voice, SMS, and data services
- Bundle active, inactive, expired, and exhausted states
- Out-of-bundle charging
- Rounding rules
- Unsupported country pairs and zones
- Missing balance scenarios

If testers miss edge cases, defects can escape into billing or customer-facing
flows. If expected charges are calculated inconsistently, false failures can
slow down release sign-off.

### Problem 3 - AI can help, but uncontrolled generation is risky

For charging validation, hallucinated tariff rules or incorrect expected
charges would be unacceptable. So the design needed a clear boundary:

- RAG should provide grounding from the requirement documents.
- Deterministic agents should create repeatable QA artifacts.
- Expected charge calculation should be rule-based.
- The final report should clearly separate execution failures from human review
  items.

This was the main engineering principle behind the POC.

---

## 3. My Developer Contribution

I designed and implemented the Rating Validator POC as an end-to-end agentic QA
workflow for telecom charging validation.

My main contribution was converting a manual QA process into a structured
pipeline:

```text
Requirement Documents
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

I focused on four areas:

1. Building the RAG foundation for telecom requirement documents.
2. Creating a deterministic LangGraph workflow with role-based agents.
3. Implementing charging logic for voice, SMS, data, and bundles.
4. Making the POC easy to run through both CLI scripts and FastAPI endpoints.

---

## 4. Architecture and Technical Design

### RAG document ingestion

The system reads Markdown requirement documents from `data/sample_docs/`:

- `hld_rating_validator.md`
- `lld_voice_sms_data_rating.md`
- `rating_rules.md`

The ingestion flow loads the documents, chunks them by section, extracts simple
metadata such as document type, service type, country, zone, and bundle, then
stores embeddings in Qdrant.

The POC supports:

- Mock embeddings for repeatable demos without an OpenAI API key.
- OpenAI embeddings when `AI_PROVIDER=openai` is configured.
- Qdrant local mode, memory mode, and server mode.

This made the demo flexible: it can run fully offline in Mock Mode, but it also
has a path to use real embedding models.

### LangGraph workflow

I used LangGraph to model the QA process as a sequential workflow:

```text
Scoping Agent
    |
STP Agent
    |
Scripting Agent
    |
Execution Analysis Agent
```

Each agent has a clear responsibility:

- **Scoping Agent:** creates high-level telecom validation scenarios.
- **STP Agent:** converts scope scenarios into structured test cases with
  expected charges.
- **Scripting Agent:** creates mock RTE-style execution scripts.
- **Execution Analysis Agent:** compares expected charges with mock actual
  results and prepares the exit report.

This separation made the workflow easy to explain, test, and extend.

### Deterministic QA generation

One important design decision was keeping the generated QA artifacts
deterministic.

The project uses RAG to retrieve relevant requirement context, but the agents
produce controlled outputs. This avoids random test generation and gives the
same result every time during a demo.

For example:

- A 61-second UK-to-India voice call is rounded to 2 minutes.
- Voice charging is calculated at 0.50 GBP per minute.
- SMS Japan-to-China charging is calculated at 0.20 GBP per SMS.
- Zone 2 data charging is calculated at 2.00 GBP per GB.
- DATA1GB gives the first 1 GB free when active.

This makes the POC suitable for QA discussions because the expected results are
auditable.

### API and CLI execution

I exposed the workflow in two ways:

- CLI scripts for local demos:
  - `scripts/create_sample_data.py`
  - `scripts/run_ingestion.py`
  - `scripts/run_full_workflow.py`
- FastAPI endpoints:
  - `GET /health`
  - `POST /sample-data/create`
  - `POST /documents/index`
  - `POST /workflow/run-full`
  - `GET /outputs`

This means the same core services can be used from a terminal demo or from an
API-driven integration flow.

---

## 5. End-to-End Workflow

The demo flow is:

1. Create sample telecom requirement documents and mock execution results.
2. Ingest HLD, LLD, and rating-rule documents.
3. Chunk the documents and store embeddings in Qdrant.
4. Retrieve relevant requirement context for rating validation.
5. Run the LangGraph workflow.
6. Generate scope, STP, scripts, and exit report.
7. Review pass/fail counts, failed cases, root causes, and human review items.

The generated artifacts are:

- `generated_scope.csv`
- `generated_scope.json`
- `generated_stp.csv`
- `generated_stp.xlsx`
- `generated_scripts.txt`
- `exit_report.md`
- `exit_report.json`

---

## 6. Example Output

The current workflow generates 18 telecom charging test cases.

Expected demo result:

```text
Total test cases: 18
Passed: 16
Failed: 2
Exit decision: Not ready for sign-off.
```

The two failed cases are intentional mock mismatches:

- `TC_004`: VOICE100 exhausted bundle out-of-bundle call.
- `TC_016`: DATA1GB expired bundle ignored.

The failure category is identified as a bundle configuration or expected charge
mismatch issue, and the exit report marks the release as not ready for sign-off.

The workflow also highlights human review items such as unsupported country
pairs, unsupported data zones, and missing balance scenarios.

---

## 7. Key Technical Decisions

### Decision 1 - Use RAG for grounding, not uncontrolled generation

I used Qdrant as the vector store so the system could retrieve relevant HLD,
LLD, and rating-rule context before generating QA artifacts. This keeps the POC
connected to requirement documents instead of relying on free-form assumptions.

### Decision 2 - Keep charging calculations deterministic

Expected charges are calculated with deterministic business logic. This is
important because QA teams must be able to explain why a test case expects a
specific charge.

### Decision 3 - Use LangGraph for workflow orchestration

The process naturally maps to multiple stages: scoping, STP generation,
scripting, and execution analysis. LangGraph made that flow explicit and helped
keep agent responsibilities separate.

### Decision 4 - Make the demo runnable without external dependencies

Mock Mode avoids dependency on an OpenAI API key. Local Qdrant mode avoids
requiring a separate vector database server. This makes the POC reliable for
interview and local demo scenarios.

### Decision 5 - Export everything in QA-friendly formats

Instead of only returning API JSON, the project exports CSV, Excel, text,
Markdown, and JSON files. This matches how QA teams usually review, share, and
sign off validation artifacts.

---

## 8. Testing and Quality

I added pytest coverage for the important workflow behavior:

- Sample data creation
- Deterministic mock embeddings
- Required service coverage across voice, SMS, and data
- STP charge calculation
- Script generation
- Execution failure detection
- Full workflow execution in Mock Mode
- Local Qdrant mode

The tests confirm that the workflow consistently generates 18 test cases and
detects the intended failed cases.

---

## 9. Result / Impact

This POC demonstrates how a telecom QA team could move from manually preparing
rating validation artifacts to an AI-assisted workflow.

The main impact is:

- Faster generation of QA scope and STP cases.
- Better coverage of edge and negative scenarios.
- Traceable connection between test cases and requirement references.
- Repeatable execution through deterministic agents.
- Clear release sign-off support through the generated exit report.
- Demo-ready architecture using FastAPI, LangGraph, Qdrant, and RAG.

The project is intentionally small, but it shows the core architecture needed
for a larger enterprise workflow.

---

## 10. Interview Explanation

If I explain this project in an interview, I would say:

> I built a Rating Validator POC for telecom charging QA. The problem was that
> testers usually read HLD, LLD, and rating-rule documents manually, then create
> test scenarios, STP cases, execution scripts, and exit reports by hand. I
> designed an agentic workflow where requirement documents are indexed in
> Qdrant, relevant context is retrieved through RAG, and a LangGraph workflow
> generates QA artifacts in stages. The workflow has separate agents for
> scoping, STP generation, script generation, and execution analysis. I kept the
> charge calculation deterministic because billing QA needs repeatability and
> auditability. In the demo, the system generates 18 telecom test cases across
> voice, SMS, data, bundles, edge cases, and negative scenarios. It compares
> expected and actual charges, identifies two intentional failures, and produces
> an exit report saying the release is not ready for sign-off.

---

## 11. STAR Format

### Situation

Telecom charging QA requires testers to validate voice, SMS, data, bundles, and
negative scenarios by reading multiple requirement documents and manually
creating test artifacts.

### Task

I wanted to build a POC that could show how RAG and agentic workflows can
support this process while keeping outputs deterministic and auditable.

### Action

I implemented a FastAPI and CLI-based system that creates sample telecom
documents, indexes them in Qdrant, retrieves relevant context, and runs a
LangGraph workflow. The workflow generates scope cases, STP cases, RTE-style
scripts, and an exit report. I also added deterministic mock embeddings, OpenAI
embedding support, local/memory/server Qdrant modes, and pytest coverage.

### Result

The final POC generates 18 test cases, exports QA-ready artifacts, detects 2
intentional charging mismatches, flags human review scenarios, and produces a
clear exit decision. It is easy to run locally and easy to explain in an
interview as a practical AI-assisted QA automation project.

---

## 12. Demo Commands

For a live walkthrough, I can run the POC from the repository root:

```bash
python scripts/create_sample_data.py
python scripts/run_ingestion.py
python scripts/run_full_workflow.py
```

To show the API version:

```bash
uvicorn app.main:app --reload
```

Then call:

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/workflow/run-full
curl http://127.0.0.1:8000/outputs
```

During the demo, I would open:

- `data/output/generated_scope.csv`
- `data/output/generated_stp.xlsx`
- `data/output/generated_scripts.txt`
- `data/output/exit_report.md`

These files prove that the system is not just returning a chat response. It is
creating real QA artifacts that a tester or release owner can review.

---

## 13. Interview Follow-Up Points

### Why did you use Qdrant?

I used Qdrant to store embeddings for HLD, LLD, and rating-rule chunks. This
allows the workflow to retrieve relevant requirement context before generating
QA artifacts. It also makes the architecture closer to a real RAG backend
instead of a static script.

### Why did you use deterministic agents instead of fully generative agents?

In telecom charging QA, repeatability is more important than creative
generation. Expected charges and pass/fail decisions must be explainable. That
is why retrieval is AI-style, but charge calculation and artifact generation are
controlled.

### How would you extend this into a real enterprise system?

I would replace sample documents with real requirement repositories, connect the
execution analysis step to real rating engine output, add user approval for
human-review scenarios, store run history in a database, and add authentication,
observability, and CI/CD deployment.

### What was the biggest technical learning?

The key learning was deciding where AI should be used and where deterministic
logic should stay in control. For this domain, AI is useful for requirement
retrieval and workflow assistance, but the billing logic itself must remain
auditable.

---

## 14. Future Enhancements

The next version of this POC could include:

- Uploading real HLD, LLD, and tariff files through the API.
- Generating additional scenarios dynamically from retrieved rules.
- Adding a human approval workflow for unsupported zones and missing balance.
- Connecting to a real rating engine or RTE output source.
- Persisting workflow runs and reports in a database.
- Adding a UI for QA users to review scope, approve STP cases, and download
  reports.
- Adding model-based summarization for release notes while keeping charge
  validation deterministic.

---

## 15. Short Version

Rating Validator is an agentic AI POC for telecom charging QA. It uses RAG over
HLD, LLD, and rating-rule documents, stores embeddings in Qdrant, runs a
LangGraph workflow, and exports QA artifacts such as scope, STP, scripts, and
exit reports. The key design decision was to combine AI-style retrieval with
deterministic QA generation so the outputs remain repeatable, auditable, and
safe for charging validation.
