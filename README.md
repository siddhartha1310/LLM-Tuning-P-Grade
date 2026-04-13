# LLM-Tuning-P-Grade (Invoice Data Extraction)

This repository contains a complete, production-grade pipeline for fine-tuning an LLM to extract structured data (JSON) from raw invoice text. It covers data generation, PII scrubbing, version control (DVC), fine-tuning (via Google Colab), evaluation (MLflow/Promptfoo), and local serving with observability (Langfuse).

## 🚀 Features

- **Data Pipeline**: Automated generation of synthetic invoice data with PII scrubbing (piiscrub/Faker).
- **Versioning**: DVC-backed datasets for reproducibility.
- **Fine-Tuning**: Ready-to-use Colab notebook for SFT/DPO tuning on GGUF models.
- **Evaluation**: Integrated MLflow tracking and Promptfoo for LLM output validation.
- **Observability**: Full stack with Langfuse for tracing and Evidently for drift detection.
- **Containerized**: Local API deployment via Docker Compose.

---

## 🛠️ Tech Stack

- **Model**: LLM (GGUF format) optimized for extraction.
- **Inference**: Ollama (Local) / FastAPI (REST API).
- **Tracking**: MLflow & Langfuse.
- **Monitoring**: Evidently (Drift reports).
- **Data**: DVC (Data Version Control).

---

## 🏗️ Getting Started

### 1. Setup Environment
```bash
# Clone the repository
git clone https://github.com/siddhartha1310/LLM-Tuning-P-Grade.git
cd LLM-Tuning-P-Grade

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Data Preparation
The pipeline generates synthetic data, scrubs PII, and versions it using DVC.
```bash
make scrub
make version
```

### 3. Fine-Tuning (Google Colab)
Fine-tuning is handled externally to leverage GPU resources:
1. Upload `data/sft/train.jsonl` and `val.jsonl` to Google Drive.
2. Open `notebooks/colab_train.ipynb` in Colab.
3. Run the notebook to produce your `.gguf` model file.
4. Download the GGUF to the project root and create the Ollama model:
   ```bash
   ollama create invoice-extractor -f Modelfile
   ```

### 4. Evaluation
Run behavioral and performance tests using MLflow and Promptfoo:
```bash
make eval
```

---

## 🌐 Serving & Observability

Start the local production-like stack (FastAPI, Langfuse, Label Studio):
```bash
make serve
```
- **Inference API**: `http://localhost:8000`
- **Langfuse (Tracing)**: `http://localhost:3000`
- **Label Studio (HITL)**: `http://localhost:8080`

### Drift Detection
Monitor for data drift in production logs:
```bash
make monitor
```

---

## 📁 Project Structure
- `src/`: Core logic for data generation, evaluation, and serving.
- `data/`: Versioned datasets (via DVC).
- `notebooks/`: Colab-ready training scripts.
- `evals/`: Evaluation configs (Promptfoo/MLflow).
- `configs/`: System configurations.
- `Makefile`: Unified command interface.

---

## 📝 License
This project is for educational and portfolio purposes.
