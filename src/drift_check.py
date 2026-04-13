import json
import pandas as pd
from pathlib import Path
from loguru import logger

# Configuration
REFERENCE_DATA = Path("data/sft/val.jsonl")
CURRENT_DATA = Path("data/drift_buffer.jsonl")
REPORT_PATH = Path("drift_report.html")

def load_jsonl(path: Path) -> pd.DataFrame:
    """Loads JSONL file and flattens assistant content or direct JSON."""
    if not path.exists():
        return pd.DataFrame()
    
    data = []
    try:
        with open(path, "r") as f:
            for line in f:
                if not line.strip():
                    continue
                record = json.loads(line)
                # If it's from val.jsonl (SFT format)
                if "messages" in record:
                    # Extract the assistant response (the JSON)
                    content = record["messages"][1]["content"]
                    data.append(json.loads(content))
                else:
                    # If it's from drift_buffer.jsonl (direct JSON)
                    data.append(record)
    except Exception as e:
        logger.error(f"Error loading {path}: {e}")
    
    return pd.DataFrame(data)

def run_drift_check():
    logger.info("Starting manual drift detection (Python 3.14 fallback)...")
    
    # 1. Load Data
    ref_df = load_jsonl(REFERENCE_DATA)
    curr_df = load_jsonl(CURRENT_DATA)
    
    if ref_df.empty:
        logger.error("Reference data (val.jsonl) is missing or empty.")
        return
    
    if curr_df.empty:
        logger.warning("Current data (drift_buffer.jsonl) is empty. Drift check skipped.")
        return

    logger.info(f"Reference records: {len(ref_df)}, Current records: {len(curr_df)}")

    # 2. Simple Drift Metrics
    metrics = []
    
    # Numeric Drift (Total)
    if "total" in ref_df.columns and "total" in curr_df.columns:
        ref_mean = ref_df["total"].mean()
        curr_mean = curr_df["total"].mean()
        drift_pct = abs(ref_mean - curr_mean) / ref_mean if ref_mean != 0 else 0
        metrics.append({
            "feature": "total",
            "reference_mean": f"{ref_mean:.2f}",
            "current_mean": f"{curr_mean:.2f}",
            "drift_score": f"{drift_pct:.2%}",
            "status": "DRIFT" if drift_pct > 0.2 else "OK"
        })

    # Categorical Drift (Vendor)
    if "vendor" in ref_df.columns and "vendor" in curr_df.columns:
        ref_count = ref_df["vendor"].nunique()
        curr_count = curr_df["vendor"].nunique()
        metrics.append({
            "feature": "vendor (unique count)",
            "reference_value": ref_count,
            "current_value": curr_count,
            "drift_score": "N/A",
            "status": "OK"
        })

    # Schema Drift (Currency availability)
    if "currency" in ref_df.columns and "currency" in curr_df.columns:
        ref_nulls = ref_df["currency"].isna().mean()
        curr_nulls = curr_df["currency"].isna().mean()
        metrics.append({
            "feature": "currency (null rate)",
            "reference_null_rate": f"{ref_nulls:.2%}",
            "current_null_rate": f"{curr_nulls:.2%}",
            "drift_score": f"{abs(ref_nulls - curr_nulls):.2%}",
            "status": "WARN" if abs(ref_nulls - curr_nulls) > 0.1 else "OK"
        })

    # 3. Generate HTML Report
    html_content = f"""
    <html>
    <head>
        <title>Manual Drift Report</title>
        <style>
            body {{ font-family: sans-serif; margin: 20px; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            .OK {{ color: green; font-weight: bold; }}
            .DRIFT {{ color: red; font-weight: bold; }}
            .WARN {{ color: orange; font-weight: bold; }}
        </style>
    </head>
    <body>
        <h1>Invoice Extraction Drift Report</h1>
        <p>Reference records: {len(ref_df)} | Current records: {len(curr_df)}</p>
        <table>
            <tr>
                <th>Feature</th>
                <th>Reference</th>
                <th>Current</th>
                <th>Drift Score</th>
                <th>Status</th>
            </tr>
    """
    for m in metrics:
        status_class = m["status"]
        ref_val = m.get("reference_mean") or m.get("reference_value") or m.get("reference_null_rate")
        curr_val = m.get("current_mean") or m.get("current_value") or m.get("current_null_rate")
        html_content += f"""
            <tr>
                <td>{m['feature']}</td>
                <td>{ref_val}</td>
                <td>{curr_val}</td>
                <td>{m['drift_score']}</td>
                <td class="{status_class}">{m['status']}</td>
            </tr>
        """
    
    html_content += """
        </table>
    </body>
    </html>
    """
    
    with open(REPORT_PATH, "w") as f:
        f.write(html_content)
    
    logger.success(f"Manual drift report saved to {REPORT_PATH}")

if __name__ == "__main__":
    run_drift_check()
