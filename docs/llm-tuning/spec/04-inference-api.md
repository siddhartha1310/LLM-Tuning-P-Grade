## Overview
Build and start the FastAPI inference server that wraps the Ollama model with Pydantic-enforced output, returning structured `InvoiceOutput` or a typed 422 error on schema failure.

Depends on: Slice 03 (for `pydantic_check.py` InvoiceOutput schema)
Testable when: `curl -X POST localhost:8000/extract -d '{"invoice_text": "INV-001 Acme Rs.1593"}' -H "Content-Type: application/json"` returns HTTP 200 with valid InvoiceOutput JSON, or HTTP 422 with detail on bad model output.

---

## CONTRACT

### HTTP Endpoint
`POST /extract`
- Request body: `{"invoice_text": "<raw_invoice_string>"}`
- Success response (200): `InvoiceOutput` JSON object (vendor, invoice_id, date, total, currency, line_items)
- Failure response (422): FastAPI default validation error with `detail` array — never a 500 crash
- Health check: `GET /health` → `{"status": "ok", "model": "invoice-extractor"}`

---

## INTERNAL

### Technical Specification
- `src/serve.py`: single FastAPI app, no auth, no background tasks in this slice
- `ollama.generate()` call with `stream=False`; response parsed via `InvoiceOutput.model_validate_json()`
- If `ValidationError` raised: re-raise as FastAPI `HTTPException(422)` — handled in Slice 06 for HITL queue
- Port: 8000 (uvicorn)

### Acceptance Criteria
- AC-1: `uvicorn src.serve:app --port 8000` starts without error and logs startup message.
- AC-2: `GET /health` returns `{"status": "ok", "model": "invoice-extractor"}`.
- AC-3: Valid invoice text → 200 response with all 6 InvoiceOutput fields present.
- AC-4: Intentionally bad prompt (empty string) → 422 response, not a 500 crash.
- AC-5: Response time for a typical invoice string is under 120 seconds on laptop CPU (MANUAL).

### Subtasks
1. **`src/serve.py` base**: FastAPI app with `/health` and `/extract` routes; import `InvoiceOutput` from `pydantic_check.py`; call `ollama.generate()`; return `InvoiceOutput.model_validate_json(resp["response"])`.
2. **Error handling**: Wrap `model_validate_json` in try/except `ValidationError`; re-raise as `HTTPException(status_code=422, detail=str(e))`.
3. **Manual test**: Run server, POST two sample invoices (one valid, one edge case), confirm correct response codes.

### Out of Scope
- Authentication or API keys
- Async/streaming response
- Request logging (added in Slice 05)
- Review queue write (added in Slice 06)
