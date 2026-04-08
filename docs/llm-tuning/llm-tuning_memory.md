# llm-tuning_memory.md — Domain Memory

## Current Slice
- Slice 01 — Data Pipeline

## Status
- [x] Folder structure creation
- [x] `requirements.txt` creation
- [x] One-time installs
- [x] Service verification
- [x] Document stubs

## Known Issues
- None

## Decisions
- See `docs/llm-tuning/spec/00-environment.md` for ADRs.

## Prevention & Memory Management
- **Issue**: OpenBLAS/Ollama memory allocation failure in constrained environments.
- **Fix**: Limit threads for math libraries.
  - Set `OMP_NUM_THREADS=1`
  - Set `OPENBLAS_NUM_THREADS=1`
- **Ollama**: Use `rag-ollama` container or start local binary with `OLLAMA_HOST=127.0.0.1` and `OLLAMA_NUM_PARALLEL=1`.
- **MLflow**: Use lightweight SQLite backend (`--backend-store-uri sqlite:///mlflow.db`) to minimize footprint.
