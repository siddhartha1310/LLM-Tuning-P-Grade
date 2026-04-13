import json
import uuid
import subprocess
import sys
from datetime import datetime
from pathlib import Path
import os
from fastapi import FastAPI, HTTPException, Request
from loguru import logger

app = FastAPI()

# Configuration
MODEL_NAME = os.getenv("MODEL_NAME", "invoice-extractor")
REVIEW_QUEUE = Path("data/hitl/review_queue.jsonl")

def log_to_review_queue(invoice_text: str, model_output: str, error_detail: str):
    try:
        REVIEW_QUEUE.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "invoice_text": invoice_text,
            "raw_model_output": model_output,
            "error": error_detail
        }
        with open(REVIEW_QUEUE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
    except Exception as e:
        logger.error(f"Failed to write to review queue: {e}")

@app.get("/health")
async def health():
    return {"status": "ok", "model": MODEL_NAME}

@app.post("/extract")
async def extract(request: Request):
    try:
        try:
            body = await request.json()
            invoice_text = body.get("invoice_text", "")
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid JSON")

        if not invoice_text:
            log_to_review_queue("", "", "Empty text")
            raise HTTPException(status_code=422, detail="Empty text")

        
        # Call standalone inference script
        cmd = [sys.executable, "src/infer_one.py", MODEL_NAME, f"Extract structured JSON from this invoice:\n{invoice_text}"]
        result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        
        output_text = result.stdout.strip()
        
        if output_text.startswith("ERROR:"):
            raise Exception(output_text)

        from src.pydantic_check import InvoiceOutput
        try:
            validated = InvoiceOutput.model_validate_json(output_text)
            return validated.model_dump()
        except Exception as e:
            log_to_review_queue(invoice_text, output_text, str(e))
            raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        with open("data/hitl/final_crash_log.txt", "a") as f:
            f.write(f"ULTIMATE CRASH: {type(e).__name__}: {e}\n")
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
