.PHONY: scrub version train-colab eval serve monitor all

# Variables
PYTHON = python
OLLAMA = ollama
DVC = dvc
DOCKER_COMPOSE = docker-compose

# 1. Data Pipeline
scrub:
	@echo "--- Scrubbing PII and Generating SFT/DPO data ---"
	$(PYTHON) -m src.scrub
	$(PYTHON) -m src.generate_data --count 3000
	$(PYTHON) -m src.generate_dpo

# 2. Versioning
version:
	@echo "--- Versioning data with DVC ---"
	$(DVC) add data/raw data/cleaned data/sft data/dpo
	git add data/*.dvc data/.gitignore
	@echo "Run 'git commit -m \"Update datasets\"' manually to version in git."

# 3. Training (Instructions only)
train-colab:
	@echo "--- Colab Training Instructions ---"
	@echo "1. Upload data/sft/train.jsonl and val.jsonl to your Google Drive."
	@echo "2. Open notebooks/colab_train.ipynb in Google Colab."
	@echo "3. Run all cells to fine-tune and export invoice-extractor-Q4_K_M.gguf."
	@echo "4. Download the GGUF to the project root."
	@echo "5. Run 'ollama create invoice-extractor -f Modelfile'."

# 4. Evaluation
eval:
	@echo "--- Running MLflow and Promptfoo Evals ---"
	set OMP_NUM_THREADS=1 && set OPENBLAS_NUM_THREADS=1 && $(PYTHON) -m src.evaluate
	npx promptfoo eval --config evals/invoice.yaml
	@echo "Run 'npx promptfoo view' to see the full HTML report."

# 5. Serving
serve:
	@echo "--- Starting Inference API and Services ---"
	$(DOCKER_COMPOSE) up -d
	@echo "API will be available at http://localhost:8000"
	@echo "Langfuse at http://localhost:3000"
	@echo "Label Studio at http://localhost:8080"

# 6. Monitoring
monitor:
	@echo "--- Generating Drift Report ---"
	$(PYTHON) -m src.drift_check
	@echo "Opening drift_report.html..."
	start drift_report.html

# 7. Full Pipeline (excluding Colab)
all: scrub version eval serve
	@echo "--- Full Pipeline Completed ---"
