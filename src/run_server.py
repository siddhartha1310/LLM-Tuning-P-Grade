import os
import subprocess
import sys

# Crucial thread limits for stability in this environment
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["LANGFUSE_DISABLED"] = "true"
os.environ["PYTHONIOENCODING"] = "utf-8"

if __name__ == "__main__":
    # Start uvicorn as a subprocess to ensure env vars are applied to the entire process tree
    cmd = [sys.executable, "-m", "uvicorn", "src.serve:app", "--host", "0.0.0.0", "--port", "8000"]
    subprocess.run(cmd)
