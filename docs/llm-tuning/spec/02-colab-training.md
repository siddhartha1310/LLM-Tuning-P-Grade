## Overview
Write the Colab training notebook (SFT → DPO → GGUF export), run it on a free T4, download the GGUF, and register the model with Ollama on the laptop.

Depends on: Slice 01
Testable when: `ollama run invoice-extractor "INV-001 Acme Corp Total Rs.1593 incl 18% GST"` returns a JSON string containing `vendor` and `total` keys within 60 seconds.

---

## CONTRACT

### Ollama Model
- Model name: `invoice-extractor`
- Registered via: `ollama create invoice-extractor -f Modelfile`
- REST endpoint (used by Slices 03, 04, 05, 06): `POST http://localhost:11434/api/generate`
  - Body: `{"model": "invoice-extractor", "prompt": "<invoice_text>", "stream": false}`
  - Response: `{"response": "<json_string>", ...}`
- System prompt (set in Modelfile): `"You are an invoice data extractor. Always respond with valid JSON only."`

### GGUF Artifact
- File: `invoice-extractor-Q4_K_M.gguf` in project root
- Size: ~2.5GB
- Quantization: Q4_K_M via Unsloth `save_pretrained_gguf`

---

## INTERNAL

### Technical Specification
- Notebook cells: (1) install Unsloth + TRL on Colab, (2) SFT training, (3) DPO training, (4) GGUF export + download trigger
- QLoRA config: `r=16, lora_alpha=32, target_modules=["q_proj","v_proj","k_proj","o_proj"]`, `use_gradient_checkpointing="unsloth"`
- SFT: `num_train_epochs=3`, `output_dir="/content/sft_out"`, `max_seq_length=2048`
- DPO: `beta=0.1`, `output_dir="/content/dpo_out"`
- Expected Colab duration: SFT ~40 min, DPO ~18 min, export ~5 min
- Modelfile system prompt locks JSON-only output mode

### Acceptance Criteria
- AC-1: `notebooks/colab_train.ipynb` exists with 4 clearly labelled cells (install, SFT, DPO, export).
- AC-2: `invoice-extractor-Q4_K_M.gguf` exists in project root after download.
- AC-3: `Modelfile` exists with correct FROM path and SYSTEM prompt.
- AC-4: `ollama list` shows `invoice-extractor` model registered.
- AC-5: `ollama run invoice-extractor "test invoice total 100"` returns a string that `json.loads()` parses without error. (MANUAL — assess JSON quality)

### Subtasks
1. **Write `notebooks/colab_train.ipynb`**: Four cells — install cell (pip Unsloth+TRL), SFT cell (FastLanguageModel load + SFTTrainer), DPO cell (DPOTrainer on sft_model), GGUF export cell (`save_pretrained_gguf` + download link). Add markdown cell at top with data upload instructions.
2. **Manual Colab run**: Upload `data/sft/train.jsonl` and `data/dpo/pairs.jsonl` to Google Drive, open notebook, run all cells, download the `.gguf` file to project root.
3. **Write `Modelfile` and register**: Create Modelfile pointing to downloaded GGUF, run `ollama create invoice-extractor -f Modelfile`, verify with `ollama list`.
4. **Smoke test**: Run `ollama run invoice-extractor` with 2 sample invoice strings and confirm JSON output.

### Out of Scope
- Automated Colab execution (notebook is run manually)
- Hyperparameter search (fixed config)
- Multi-GPU or paid Colab Pro
- `configs/sft.yaml` and `configs/dpo.yaml` are stubs only in this slice — not loaded by notebook
