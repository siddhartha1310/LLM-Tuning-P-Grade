import json
import os
from pathlib import Path
from loguru import logger
from src.pydantic_check import InvoiceOutput

# Configuration
LABEL_STUDIO_EXPORT = Path("data/hitl/label_studio_export.json")
DPO_PAIRS_PATH = Path("data/dpo/pairs.jsonl")

def process_label_studio_export():
    """
    Reads Label Studio JSON export and appends DPO pairs to pairs.jsonl.
    Expects Label Studio format where 'invoice_text' and 'raw_model_output' 
    are in data, and correction is in result.
    """
    if not LABEL_STUDIO_EXPORT.exists():
        logger.warning(f"Label Studio export file not found: {LABEL_STUDIO_EXPORT}")
        return

    with open(LABEL_STUDIO_EXPORT, "r") as f:
        tasks = json.load(f)

    logger.info(f"Processing {len(tasks)} tasks from Label Studio...")
    new_pairs = 0

    for task in tasks:
        # Check if task is annotated
        if not task.get("annotations"):
            continue
        
        annotation = task["annotations"][0]
        # Label Studio stores result in a list
        results = annotation.get("result", [])
        
        corrected_json = None
        for r in results:
            if r.get("from_name") == "correction":
                corrected_json = r.get("value", {}).get("text", [None])[0]
                break
        
        if not corrected_json:
            continue

        # Data from review_queue.jsonl was imported into 'data'
        invoice_text = task["data"].get("invoice_text")
        rejected_json = task["data"].get("raw_model_output")

        # Validate human correction
        try:
            # Ensure it's valid JSON and matches schema
            # We strip potential markdown code blocks if human added them
            clean_corrected = corrected_json.strip().replace("```json", "").replace("```", "").strip()
            InvoiceOutput.model_validate_json(clean_corrected)
            
            # Format as DPO record
            dpo_record = {
                "prompt": f"Extract structured JSON from this invoice:\n{invoice_text}",
                "chosen": clean_corrected,
                "rejected": rejected_json
            }
            
            # Append to pairs.jsonl
            with open(DPO_PAIRS_PATH, "a") as out_f:
                out_f.write(json.dumps(dpo_record) + "\n")
            
            new_pairs += 1
            logger.info(f"Added new DPO pair for task {task['id']}")
            
        except Exception as e:
            logger.error(f"Validation failed for correction in task {task['id']}: {e}")

    logger.success(f"Successfully processed {new_pairs} new DPO pairs.")

if __name__ == "__main__":
    process_label_studio_export()
