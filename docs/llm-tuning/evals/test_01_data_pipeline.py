import os
import json
import pytest
from pathlib import Path
from loguru import logger

# Feature: Data Pipeline
# Spec: docs/llm-tuning/spec/01-data-pipeline.md
# Test Types Included: INTEGRATION
# Status: stable

@pytest.fixture
def data_paths():
    return {
        "raw": Path("data/raw"),
        "cleaned": Path("data/cleaned"),
        "sft_train": Path("data/sft/train.jsonl"),
        "sft_val": Path("data/sft/val.jsonl"),
        "dpo": Path("data/dpo/pairs.jsonl")
    }

def test_ac1_scrubbing_completeness(data_paths):
    logger.info("Starting test for AC-1: data/cleaned/ contains same file count as data/raw/ and is PII-free")
    raw_files = list(data_paths["raw"].glob("*.txt"))
    cleaned_files = list(data_paths["cleaned"].glob("*.txt"))
    
    logger.info(f"Raw files: {len(raw_files)}, Cleaned files: {len(cleaned_files)}")
    assert len(raw_files) == len(cleaned_files)
    
    # Check for PII patterns in cleaned files (simple check for common patterns)
    # Since we use [REDACTED_TYPE], we check for absence of typical PII
    pii_patterns = ["@", "IN", "INV-"] # IBANs start with IN in our generator
    
    for cf in cleaned_files:
        content = cf.read_text()
        # piiscrub 0.1.2 uses <REDACTED>
        assert "@" not in content
        assert "<REDACTED>" in content
        # Ensure no raw IBAN (IN followed by digits and APEX)
        import re
        assert not re.search(r"IN\d{2}APEX", content)
        
    logger.success("AC-1 PASSED")

def test_ac2_sft_line_counts(data_paths):
    logger.info("Starting test for AC-2: SFT line counts")
    with open(data_paths["sft_train"], "r") as f:
        train_lines = len(f.readlines())
    with open(data_paths["sft_val"], "r") as f:
        val_lines = len(f.readlines())
        
    logger.info(f"Train lines: {train_lines}, Val lines: {val_lines}")
    assert train_lines >= 1800
    assert val_lines >= 200
    logger.success("AC-2 PASSED")

def test_ac3_sft_format(data_paths):
    logger.info("Starting test for AC-3: SFT record format")
    with open(data_paths["sft_train"], "r") as f:
        first_line = json.loads(f.readline())
    
    assert "messages" in first_line
    assert len(first_line["messages"]) == 2
    assert first_line["messages"][0]["role"] == "user"
    assert first_line["messages"][1]["role"] == "assistant"
    # Verify assistant content is valid JSON
    json.loads(first_line["messages"][1]["content"])
    
    logger.success("AC-3 PASSED")

def test_ac4_dpo_format(data_paths):
    logger.info("Starting test for AC-4: DPO record format")
    with open(data_paths["dpo"], "r") as f:
        lines = f.readlines()
        assert len(lines) >= 500
        first_line = json.loads(lines[0])
    
    assert "prompt" in first_line
    assert "chosen" in first_line
    assert "rejected" in first_line
    
    logger.success("AC-4 PASSED")

def test_ac5_dvc_status():
    logger.info("Starting test for AC-5: dvc status")
    import subprocess
    result = subprocess.run(["python", "-m", "dvc", "status"], capture_output=True, text=True)
    logger.info(f"DVC Status output: {result.stdout}")
    assert "Data and pipelines are up to date." in result.stdout or result.stdout.strip() == ""
    logger.success("AC-5 PASSED")
