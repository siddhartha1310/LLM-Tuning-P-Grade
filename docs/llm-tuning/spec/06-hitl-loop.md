## Overview
Close the feedback loop: failed extractions from the API are queued for human review in Label Studio, and corrections are appended to `data/dpo/pairs.jsonl` to feed the next Colab training run.

Depends on: Slice 05
Testable when: A deliberately bad POST to `/extract` triggers a 422, `data/hitl/review_queue.jsonl` has a new entry, and after manual correction in Label Studio (`localhost:8080`) the corrected pair appears in `data/dpo/pairs.jsonl`.

---

## CONTRACT

### Review Queue Record (written by serve.py, read by Label Studio export script)
`data/hitl/review_queue.jsonl` — one JSON object per line:
```json
{
  "id": "<uuid>",
  "timestamp": "<ISO-8601>",
  "invoice_text": "<raw_input>",
  "raw_model_output": "<string_that_failed_validation>",
  "error": "<ValidationError detail string>"
}
```

### DPO Pair Output (appended to data/dpo/pairs.jsonl on correction)
Follows the existing DPO record shape from Slice 01 CONTRACT:
```json
{
  "prompt": "Extract structured JSON from this invoice:\n<invoice_text>",
  "chosen": "<corrected_json_from_human>",
  "rejected": "<raw_model_output_that_failed>"
}
```

---

## INTERNAL

### Technical Specification
- Label Studio Docker: `heartexlabs/label-studio:latest`, port 8080, volume `./data/hitl:/label-studio/data`
- Label Studio project: JSON import/export, labeling interface shows `invoice_text` + free-text JSON correction field
- `serve.py` 422 handler: before re-raising HTTPException, write review queue record with `uuid4()` + `datetime.now().isoformat()`
- Export script `src/export_hitl.py`: reads Label Studio completed tasks via REST API or file export, transforms to DPO pairs, appends to `data/dpo/pairs.jsonl`

### Acceptance Criteria
- AC-1: `docker-compose up labelstudio` starts and `localhost:8080` loads Label Studio.
- AC-2: A POST to `/extract` with an empty invoice string causes a 422 AND appends one record to `data/hitl/review_queue.jsonl`.
- AC-3: `review_queue.jsonl` record contains `id`, `timestamp`, `invoice_text`, `raw_model_output`, `error` keys.
- AC-4: After one manual correction in Label Studio, running `python src/export_hitl.py` appends one new DPO pair to `data/dpo/pairs.jsonl`. (MANUAL — correction step)
- AC-5: Appended DPO pair has `prompt`, `chosen` (human-corrected JSON), `rejected` (model's bad output) keys and the `chosen` value passes `InvoiceOutput.model_validate_json()`.

### Subtasks
1. **`docker-compose.yml` (Label Studio service)**: Add `labelstudio` service; map port 8080; mount `./data/hitl` volume.
2. **`serve.py` HITL write**: In the 422 exception handler, write review queue record to `data/hitl/review_queue.jsonl` via `jsonlines` append before raising HTTPException.
3. **Label Studio project setup**: Manual step — create project, configure labeling interface (JSON input + correction textarea), import from `review_queue.jsonl`. Document steps in `docs/hitl-setup.md`.
4. **`src/export_hitl.py`**: Read Label Studio export JSON, extract `invoice_text` + corrected output, validate corrected output with Pydantic, append DPO pair to `data/dpo/pairs.jsonl`.

### Out of Scope
- Automatic Label Studio import (manual import of queue in this slice)
- Webhook-based real-time sync
- Scale AI / Kili integration (prod replacement only)
