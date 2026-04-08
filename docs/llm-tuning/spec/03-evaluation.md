## Overview
Build the evaluation layer: `evaluate.py` computes 4 metrics against the val set, `evals/invoice.yaml` runs promptfoo test cases, and all results are logged to MLflow with the GGUF artifact registered in the model registry.

Depends on: Slice 02
Testable when: `mlflow ui --port 5000` shows a run named `qwen3-4b-sft-dpo-v1` with all 4 metrics logged, and `promptfoo eval --config evals/invoice.yaml` exits 0 with an HTML report.

---

## CONTRACT

### Pydantic Schema (shared with Slice 04, 06)
`src/pydantic_check.py` exports `InvoiceOutput`:
```python
class InvoiceOutput(BaseModel):
    vendor: str
    invoice_id: str
    date: str
    total: float
    currency: str
    line_items: list
```
Used by promptfoo as `file://src/pydantic_check.py` and by serve.py for response validation.

### MLflow Registry
- Experiment name: `invoice-extractor`
- Run name: `qwen3-4b-sft-dpo-v1`
- Logged params: `model`, `lora_r`, `sft_epochs`, `dpo_beta`, `dataset_size`
- Logged metrics: `json_validity_pct`, `schema_compliance_pct`, `vendor_exact_match`, `total_exact_match`
- Registered model name: `InvoiceExtractor`

---

## INTERNAL

### Technical Specification
- `evaluate.py`: loads `data/sft/val.jsonl`, calls `ollama.generate()` for each, measures 4 metrics, logs to MLflow
- `pydantic_check.py`: must be importable by promptfoo (plain Python file, no FastAPI dependency)
- `evals/invoice.yaml`: minimum 3 test cases covering valid invoice, malformed amount, GST invoice with multi-line items
- Assert types used: `is-json`, `python` (pydantic_check), `contains-json`

### Acceptance Criteria
- AC-1: `python src/evaluate.py` completes without error and prints all 4 metric values to stdout.
- AC-2: MLflow run appears at `localhost:5000` with params and metrics logged.
- AC-3: `InvoiceExtractor` model appears in MLflow model registry linked to the run.
- AC-4: `promptfoo eval --config evals/invoice.yaml` exits 0.
- AC-5: `promptfoo view` opens an HTML report showing ≥3 test cases with pass/fail per assert.
- AC-6: `json_validity_pct` ≥ 80 on val set (MANUAL — threshold may need tuning after first run).

### Subtasks
1. **`src/pydantic_check.py`**: Define `InvoiceOutput` with 6 required fields; expose a `check(output: str) -> bool` function compatible with promptfoo's `python` assert type.
2. **`src/evaluate.py`**: Iterate val set, call Ollama, compute metrics (json.loads success rate, pydantic pass rate, vendor/total exact match vs ground truth), print summary, log to MLflow, register GGUF artifact.
3. **`evals/invoice.yaml`**: Write 3 test cases (clean invoice, OCR-noisy invoice, multi-item GST invoice) with 3 assert types each.
4. **MLflow model registry**: Call `mlflow.register_model()` at end of evaluate.py; manually stage to `Staging` via MLflow UI.

### Out of Scope
- Character Error Rate metric (deferred — needs fuzzy matching library)
- CI-automated eval runs
- Comparison across multiple model versions (single run only in this slice)
