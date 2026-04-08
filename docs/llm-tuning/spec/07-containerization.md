## Overview
Package the API into a Docker image, wire the full `docker-compose.yml` (API + Langfuse + Label Studio), and wire the Makefile to automate the full pipeline from scrub → eval → serve → monitor.

Depends on: Slice 06
Testable when: `docker-compose up` starts all 3 services without error, and `make eval` completes the pipeline from val set → promptfoo HTML report without manual steps.

---

## CONTRACT

### Exposed Services (final docker-compose)
| Service | Port | Image |
|---|---|---|
| invoice-api | 8000 | Local build (Dockerfile) |
| langfuse | 3000 | langfuse/langfuse:latest |
| labelstudio | 8080 | heartexlabs/label-studio:latest |

### Makefile Targets (callable from CLI)
- `make scrub` — PII scrub + generate SFT + DPO data
- `make version` — DVC add + git commit
- `make train-colab` — prints upload/download instructions (cannot automate Colab)
- `make eval` — `evaluate.py` + `promptfoo eval` + `promptfoo view`
- `make serve` — `docker-compose up -d` + uvicorn start
- `make monitor` — `drift_check.py` + open HTML report
- `make all` — scrub → version → eval → serve

---

## INTERNAL

### Technical Specification
- Base image: `python:3.11-slim`; `COPY requirements.txt` + `pip install`; `COPY src/`; `EXPOSE 8000`; `CMD ["uvicorn", "src.serve:app", "--host", "0.0.0.0", "--port", "8000"]`
- Ollama not in Docker (runs as host process); API container calls `host.docker.internal:11434`
- `docker-compose.yml`: all 3 services, shared network `invoice-net`, volumes for Langfuse DB and Label Studio data
- Makefile: `.PHONY` declared for all targets; `@echo` for train-colab instructions

### Acceptance Criteria
- AC-1: `docker build -t invoice-extractor-api .` completes without error.
- AC-2: `docker-compose up` starts all 3 services; `docker-compose ps` shows all as `Up`.
- AC-3: `curl localhost:8000/health` returns `{"status": "ok", "model": "invoice-extractor"}` from the containerized API.
- AC-4: `make eval` runs end-to-end and opens promptfoo HTML report.
- AC-5: `make monitor` generates `drift_report.html` and opens it.
- AC-6: `make all` completes from data scrub to serving without manual intervention (except Colab step, which is announced with instructions). (MANUAL — verify no silent errors)

### Subtasks
1. **`Dockerfile`**: Write minimal python:3.11-slim image; install requirements; copy `src/`; expose 8000; set uvicorn CMD; verify build locally.
2. **`docker-compose.yml` (final)**: Consolidate all 3 services from prior slices; add `invoice-api` service using local build; configure `host.docker.internal` for Ollama; define `invoice-net` network.
3. **`Makefile`**: Write all 7 targets; test each target individually; ensure `make all` chains correctly.
4. **`requirements.txt`**: Pin all packages to exact versions from the working environment (`pip freeze > requirements.txt`); verify clean install on a fresh venv.
5. **End-to-end smoke test**: `docker-compose down`, `docker-compose up`, POST to `/extract` via containerized API, confirm Langfuse trace visible.

### Out of Scope
- Docker Hub push / image registry
- Kubernetes / GKE deployment (prod replacement only — see report/prod_mapping.md)
- CI/CD pipeline (Kubeflow / Cloud Build are prod replacements)
- Health check auto-restart policies
