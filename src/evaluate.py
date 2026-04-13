import json
import os
import time
from pathlib import Path
import ollama
import mlflow
from loguru import logger
from src.pydantic_check import InvoiceOutput, check

# Configuration
VAL_DATA = Path("data/sft/val.jsonl")
MODEL_NAME = "invoice-extractor"
EXPERIMENT_NAME = "invoice-extractor"

def evaluate():
    logger.info(f"Starting evaluation for model: {MODEL_NAME}")
    
    if not VAL_DATA.exists():
        logger.error(f"Validation data not found at {VAL_DATA}")
        return

    # Initialize MLflow
    mlflow.set_tracking_uri("http://127.0.0.1:5000")
    mlflow.set_experiment(EXPERIMENT_NAME)
    
    with mlflow.start_run(run_name=f"eval-{int(time.time())}"):
        mlflow.log_param("model", MODEL_NAME)
        
        with open(VAL_DATA, "r") as f:
            val_records = [json.loads(line) for line in f]
        
        val_records = val_records[:10]
        total_records = len(val_records)
        mlflow.log_param("val_size", total_records)
        
        json_valid_count = 0
        schema_valid_count = 0
        vendor_match_count = 0
        total_match_count = 0
        
        logger.info(f"Processing {total_records} records...")
        
        for i, record in enumerate(val_records):
            prompt = record["messages"][0]["content"]
            ground_truth_json = json.loads(record["messages"][1]["content"])
            
            try:
                # Call Ollama
                response = ollama.generate(model=MODEL_NAME, prompt=prompt, stream=False)
                output_text = response['response'].strip()
                
                # 1. JSON Validity
                try:
                    output_json = json.loads(output_text)
                    json_valid_count += 1
                    
                    # 2. Schema Compliance
                    if check(output_text):
                        schema_valid_count += 1
                        
                        # 3. Vendor Match (Case-insensitive)
                        if output_json.get("vendor", "").lower() == ground_truth_json.get("vendor", "").lower():
                            vendor_match_count += 1
                            
                        # 4. Total Match (Allow small float difference)
                        try:
                            if abs(float(output_json.get("total", 0)) - float(ground_truth_json.get("total", 0))) < 0.01:
                                total_match_count += 1
                        except (ValueError, TypeError):
                            pass
                            
                except json.JSONDecodeError:
                    logger.warning(f"Record {i}: Invalid JSON output")
                    
            except Exception as e:
                logger.error(f"Error processing record {i}: {e}")

        # Compute Metrics
        metrics = {
            "json_validity_pct": (json_valid_count / total_records) * 100,
            "schema_compliance_pct": (schema_valid_count / total_records) * 100,
            "vendor_exact_match_pct": (vendor_match_count / total_records) * 100,
            "total_exact_match_pct": (total_match_count / total_records) * 100
        }
        
        # Log to MLflow
        mlflow.log_metrics(metrics)
        
        # Log GGUF as artifact
        gguf_path = Path("invoice-extractor-Q4_K_M.gguf")
        if gguf_path.exists():
            logger.info(f"Logging artifact: {gguf_path}")
            mlflow.log_artifact(str(gguf_path))
            
            # AC-3: Register model in registry
            logger.info("Registering model in MLflow Registry...")
            try:
                # Use the run's artifact path to register
                model_uri = f"runs:/{mlflow.active_run().info.run_id}/{gguf_path.name}"
                mlflow.register_model(model_uri, "InvoiceExtractor")
                logger.success("Model registered successfully as 'InvoiceExtractor'")
            except Exception as e:
                logger.error(f"Failed to register model: {e}")
            
        logger.success("Evaluation Complete")
        for k, v in metrics.items():
            print(f"{k}: {v:.2f}%")

if __name__ == "__main__":
    evaluate()
