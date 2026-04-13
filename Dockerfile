# Use Python 3.11-slim for compatibility with Pydantic V1 dependencies (Langfuse/Evidently)
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for build
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code and necessary files
COPY src/ ./src/
COPY data/ ./data/
# Copy GGUF if needed locally, though API usually calls Ollama on host
# COPY invoice-extractor-Q4_K_M.gguf .

# Set environment variables
ENV OMP_NUM_THREADS=1
ENV OPENBLAS_NUM_THREADS=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Expose API port
EXPOSE 8000

# Start the API
CMD ["uvicorn", "src.serve:app", "--host", "0.0.0.0", "--port", "8000"]
