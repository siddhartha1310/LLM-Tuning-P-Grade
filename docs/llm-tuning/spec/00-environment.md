## Overview
Define the technical environment, folder scaffold, runtime, and all cross-cutting architecture decisions for the LLM-Tuning fine-tuning pipeline. All subsequent specs (Slice 01+) are constitutionally bound by the ADRs below.

---

## Environment

- **Language & Runtime**: Python 3.11
- **Package Manager**: pip + `requirements.txt` (pinned versions)
- **Node**: v18+ (for promptfoo CLI only)
- **Inference Runtime**: Ollama (local binary)
- **Containerization**: Docker Desktop + Docker Compose v2
- **Training**: Google Colab (external — not on laptop)
- **Local Dev Command**: `uvicorn src.serve:app --port 8000 --reload`
- **Test Command**: `python src/evaluate.py && promptfoo eval --config evals/LLM-Tuning.yaml`

---

## Folder Structure

```
LLM-Tuning/
├── data/
│   ├── raw/          # Original messy invoices
│   ├── cleaned/      # Post PII scrub
│   ├── sft/
│   │   ├── train.jsonl
│   │   └── val.jsonl
│   ├── dpo/
│   │   └── pairs.jsonl
│   └── hitl/
│       └── review_queue.jsonl
├── configs/
│   ├── sft.yaml
│   └── dpo.yaml
├── notebooks/
│   └── colab_train.ipynb
├── src/
│   ├── scrub.py
│   ├── generate_data.py
│   ├── generate_dpo.py
│   ├── pydantic_check.py
│   ├── evaluate.py
│   ├── serve.py
│   └── drift_check.py
├── evals/
│   └── llm-tuning.yaml
├── docs/
│   └── spec/
├── Makefile
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── model_card.md
└── report/
    └── prod_mapping.md
```

---

## Dependencies

```
# Training (Colab only — not installed on laptop)
# unsloth, trl — run inside Colab cell

# Laptop
transformers==4.51.0      — HF model utilities
peft==0.14.0              — LoRA/QLoRA
trl==0.16.0               — SFTTrainer, DPOTrainer (used locally for evaluate.py)
mlflow==2.21.3            — experiment tracking + model registry
dvc==3.59.0               — dataset versioning
evidently==0.6.7          — data drift detection
fastapi==0.115.12         — inference API server
uvicorn==0.34.0           — ASGI runner
pydantic==2.11.2          — output schema enforcement
piiscrub==0.3.0           — PII entity scrubbing
langfuse==2.61.0          — observability tracing
structlog==25.3.0         — structured logging
ollama==0.4.8             — Python client for Ollama REST
httpx==0.28.1             — async HTTP (FastAPI test client)
```

---

## Architecture Decisions (ADRs)

### ADR-001 — Base Model
- **Decision**: Qwen3-4B via `unsloth/Qwen3-4B-bnb-4bit`
- **Rationale**: Best quality-to-size ratio that fits T4 15GB with QLoRA; exports to GGUF Q4_K_M ~2.5GB; runs at 5–10 tok/s on laptop CPU.
- **Alternatives Considered**: Qwen3-1.7B (too small for schema accuracy), Phi-4-mini (no Unsloth notebook), Llama-3.2-3B (weaker JSON instruction following).
- **Constraint**: All training specs use this model. Any model change requires revising this ADR.

### ADR-002 — Training Platform
- **Decision**: Google Colab free tier (T4 GPU)
- **Rationale**: No local GPU. Colab T4 (15GB VRAM) handles QLoRA comfortably. Unsloth official Colab notebook exists for Qwen3.
- **Alternatives Considered**: Modal/RunPod (cost), local CPU training (days-scale, infeasible).
- **Constraint**: All GPU training happens on Colab. Laptop runs everything else. Model artifacts transferred via Google Drive → local download.

### ADR-003 — Inference Runtime
- **Decision**: Ollama (CPU mode) with GGUF Q4_K_M quantization
- **Rationale**: Zero-setup local inference. Exposes REST API at `localhost:11434`. Q4_K_M balances quality and 5–10 tok/s on laptop CPU.
- **Alternatives Considered**: llama.cpp direct (no REST), ctransformers (less maintained).
- **Constraint**: All inference in serve.py and promptfoo must use Ollama endpoint. No direct GGUF loading in Python.

### ADR-004 — API Framework
- **Decision**: FastAPI + Pydantic v2
- **Rationale**: Automatic request/response validation. `model_validate_json()` raises `422` on schema failure — no silent bad outputs.
- **Constraint**: All API endpoints must use typed Pydantic response models. Never return raw dict from LLM.

### ADR-005 — Observability
- **Decision**: Langfuse self-hosted via Docker (`langfuse/langfuse:latest`)
- **Rationale**: Free, local, no data egress. Provides trace/span/score API.
- **Constraint**: All LLM calls in serve.py must be wrapped in Langfuse trace + span.

### ADR-006 — Data Versioning
- **Decision**: DVC with local cache (no remote storage required)
- **Rationale**: Git-pins exact dataset state to each commit. `dvc checkout <tag>` restores training data at any point.
- **Constraint**: All dataset dirs (`cleaned/`, `sft/`, `dpo/`) must be tracked via `dvc add` before training. Never commit raw data blobs to Git.

### ADR-007 — Experiment Tracking
- **Decision**: MLflow local server (`localhost:5000`)
- **Rationale**: Free, local, no setup beyond `pip install mlflow`. Tracks params, metrics, and GGUF artifacts. Model registry supports lifecycle stages.
- **Constraint**: Every evaluation run must log to MLflow. GGUF artifacts registered in `InvoiceExtractor` registry before promotion to Staging/Production.

### ADR-008 — Evaluation Framework
- **Decision**: promptfoo (test runner) + Pydantic v2 (schema validator) + custom `evaluate.py` (metric computation)
- **Rationale**: promptfoo provides declarative YAML test cases with assert types; `pydantic_check.py` is the shared schema enforcer; `evaluate.py` computes exact-match metrics.
- **Constraint**: Four required metrics per run: JSON Validity %, Schema Compliance %, Vendor Exact Match, Total Exact Match.

### ADR-009 — HITL
- **Decision**: Label Studio self-hosted via Docker (`heartexlabs/label-studio:latest`)
- **Rationale**: Free, local, web UI for JSON correction. Failed extractions from serve.py feed a review queue.
- **Constraint**: All human corrections must be appended to `data/dpo/pairs.jsonl` as new chosen/rejected pairs — not written anywhere else.

### ADR-010 — Drift Detection
- **Decision**: Evidently `DataDriftPreset` on field distributions
- **Rationale**: Lightweight, runs locally, outputs HTML report. Detects when invoice field distributions shift (new vendors, currencies, formats).
- **Constraint**: Reference data = val set baseline. Run weekly or after any batch of 100+ production requests.

---

## Acceptance Criteria

- AC-1: Folder structure matches spec exactly (`tree invoice-finetune/` output verified).
- AC-2: `pip install -r requirements.txt` completes without errors on Python 3.11.
- AC-3: `ollama serve` starts and responds to `curl localhost:11434`.
- AC-4: `docker-compose up langfuse` starts and `localhost:3000` is reachable.
- AC-5: `mlflow server --port 5000` starts and `localhost:5000` is reachable.
- AC-6: `dvc init` completes inside the project root without errors.
- AC-7: `npm install -g promptfoo && promptfoo --version` prints version string.

## Change Log
- 2026-04-07: Initial environment setup.
