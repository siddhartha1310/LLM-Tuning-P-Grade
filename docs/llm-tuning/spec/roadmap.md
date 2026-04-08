# roadmap.md — Invoice Fine-Tune Pipeline
`docs/spec/roadmap.md` · Path A (Fresh Project) · Model: Qwen3-4B · Updated: 2026-04-07

---

## ADR Revision Debt
_None at project start._

## Eval Debt
_All evals pending — none written yet._

---

## 00 — Environment & Scaffold [Status: Completed]
- [x] Create folder structure (`data/`, `src/`, `configs/`, `notebooks/`, `evals/`, `report/`)
- [x] Write `requirements.txt` with pinned versions
- [x] Run one-time laptop installs (Python packages, promptfoo, Ollama, Docker)
- [x] Verify Docker Desktop running and `ollama serve` reachable
- [x] Write `model_card.md` and `report/prod_mapping.md` stubs
- [x] Evals written
- [x] Eval execution logs shared in chat (AI must paste raw terminal output, or declare PENDING)
- [x] Evals stable and passing (7/7 PASS)
- [x] Programmer confirmed tests run on local machine
- [x] UAT verified

---

## 01 — Data Pipeline [Status: Pending]
- [ ] `src/generate_data.py` — mode `--seed-raw` (50 samples in `data/raw/`)
- [ ] `src/scrub.py` — piiscrub on `data/raw/` → `data/cleaned/`
- [ ] `src/generate_data.py` — mode `--count` (3k JSONL pairs) → `data/sft/`
- [ ] `src/generate_dpo.py` — chosen/rejected pairs → `data/dpo/pairs.jsonl`
- [ ] DVC init + `dvc add` on all four data dirs, git commit
- [ ] Evals written
- [ ] Eval execution logs shared in chat
- [ ] Evals stable and passing
- [ ] Programmer confirmed tests run on local machine
- [ ] UAT verified

---

## 02 — Colab Training [Status: Pending]
- [ ] Write `notebooks/colab_train.ipynb` (SFT cell + DPO cell + GGUF export cell)
- [ ] Upload `data/sft/train.jsonl` + `data/dpo/pairs.jsonl` to Google Drive
- [ ] Run notebook on Colab T4, download `invoice-extractor-Q4_K_M.gguf`
- [ ] Write `Modelfile`, run `ollama create invoice-extractor -f Modelfile`
- [ ] Smoke-test `ollama run invoice-extractor` returns JSON
- [ ] Evals written
- [ ] Eval execution logs shared in chat
- [ ] Evals stable and passing
- [ ] Programmer confirmed tests run on local machine
- [ ] UAT verified

---

## 03 — Evaluation [Status: Pending]
- [ ] `src/evaluate.py` — runs model against val set, computes 4 metrics
- [ ] `src/pydantic_check.py` — Pydantic v2 InvoiceOutput schema check (used by promptfoo)
- [ ] `evals/invoice.yaml` — promptfoo test suite (2+ test cases, 4 assert types)
- [ ] MLflow server wired in `evaluate.py` — params + metrics + GGUF artifact logged
- [ ] `mlflow.register_model(...)` → InvoiceExtractor in registry
- [ ] Evals written
- [ ] Eval execution logs shared in chat
- [ ] Evals stable and passing
- [ ] Programmer confirmed tests run on local machine
- [ ] UAT verified

---

## 04 — Inference API [Status: Pending]
- [ ] `src/serve.py` — FastAPI `/extract` endpoint, Pydantic `InvoiceOutput` enforced
- [ ] 422 on schema failure (never crashes, returns structured error)
- [ ] `uvicorn src.serve:app --port 8000` starts cleanly
- [ ] Manual POST test confirms valid JSON response or 422 with detail
- [ ] Evals written
- [ ] Eval execution logs shared in chat
- [ ] Evals stable and passing
- [ ] Programmer confirmed tests run on local machine
- [ ] UAT verified

---

## 05 — Observability & Drift [Status: Pending]
- [ ] Add Langfuse service to `docker-compose.yml`
- [ ] Instrument `src/serve.py` with Langfuse trace + span + score
- [ ] `src/drift_check.py` — Evidently `DataDriftPreset` → `drift_report.html`
- [ ] Verify `localhost:3000` shows traces after a `/extract` call
- [ ] Evals written
- [ ] Eval execution logs shared in chat
- [ ] Evals stable and passing
- [ ] Programmer confirmed tests run on local machine
- [ ] UAT verified

---

## 06 — HITL Loop [Status: Pending]
- [ ] Add Label Studio service to `docker-compose.yml`
- [ ] `serve.py` catches `ValidationError` → appends to `data/hitl/review_queue.jsonl`
- [ ] Label Studio project configured for JSON correction tasks
- [ ] Confirmed corrections auto-append to `data/dpo/pairs.jsonl`
- [ ] Evals written
- [ ] Eval execution logs shared in chat
- [ ] Evals stable and passing
- [ ] Programmer confirmed tests run on local machine
- [ ] UAT verified

---

## 07 — Containerization & Makefile [Status: Pending]
- [ ] `Dockerfile` — API image (python:3.11-slim, uvicorn CMD)
- [ ] `docker-compose.yml` — final: API + Langfuse + Label Studio
- [ ] `Makefile` — all targets: `scrub`, `version`, `train-colab`, `eval`, `serve`, `monitor`
- [ ] `docker-compose up` starts all 3 services without errors
- [ ] `make eval` runs end-to-end from GGUF → promptfoo HTML report
- [ ] Evals written
- [ ] Eval execution logs shared in chat
- [ ] Evals stable and passing
- [ ] Programmer confirmed tests run on local machine
- [ ] UAT verified
