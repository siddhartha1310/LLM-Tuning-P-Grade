## Overview
Instrument the inference API with Langfuse tracing (via Docker) and add weekly drift detection via Evidently — both running locally without any cloud egress.

Depends on: Slice 04
Testable when: A POST to `/extract` appears as a trace in `localhost:3000`, and `python src/drift_check.py` generates `drift_report.html` without error.

---

## CONTRACT

### Langfuse Trace Shape (consumed by Slice 06 implicitly via serve.py)
Every `/extract` call must produce:
- 1 trace (`name="invoice-extraction"`)
- 1 child span (`name="ollama-generate"`, `input=invoice_text`, `output=json_string`)
- 1 score (`name="schema_valid"`, `value=1.0` on success or `0.0` on ValidationError)

---

## INTERNAL

### Technical Specification
- Langfuse Docker: `langfuse/langfuse:latest`, port 3000, `DATABASE_URL: sqlite:///./langfuse.db`, `NEXTAUTH_SECRET: local-secret`
- Langfuse Python SDK keys: `public_key="pk-local"`, `secret_key="sk-local"`, `host="http://localhost:3000"`
- Evidently: `DataDriftPreset()`, reference = full val set as DataFrame, current = last N production requests buffered in memory or written to `data/drift_buffer.jsonl`
- `src/drift_check.py`: loads reference from `data/sft/val.jsonl`, loads current from `data/drift_buffer.jsonl` (if exists), runs report, saves `drift_report.html`

### Acceptance Criteria
- AC-1: `docker-compose up langfuse` starts and `localhost:3000` loads the Langfuse dashboard.
- AC-2: After one POST to `/extract`, a trace appears in the Langfuse UI with span and score visible. (MANUAL)
- AC-3: `python src/drift_check.py` exits 0 and `drift_report.html` is created.
- AC-4: `drift_report.html` opens in browser and shows a drift summary table with at least 3 features. (MANUAL)
- AC-5: Langfuse instrumentation does NOT block or slow the `/extract` response (fire-and-forget pattern).

### Subtasks
1. **`docker-compose.yml` (Langfuse service)**: Add `langfuse` service block with env vars; mount `./langfuse.db` as volume for persistence.
2. **Instrument `src/serve.py`**: Import `Langfuse`; wrap each `/extract` call in `lf.trace()` + `trace.span()`; call `trace.score()` based on ValidationError outcome; use background thread or `asyncio.create_task` to avoid blocking.
3. **`src/drift_check.py`**: Load reference + current DataFrames from JSONL files; flatten JSON fields to columns; run `Report(metrics=[DataDriftPreset()])`; save HTML.
4. **Manual trace verification**: POST to `/extract`, open `localhost:3000`, confirm trace + span + score appear.

### Out of Scope
- Langfuse Cloud (local Docker only)
- Real-time alerting on drift threshold
- Token usage logging (deferred)
