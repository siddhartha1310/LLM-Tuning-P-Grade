# ---------------------------------------------------------------------------
# SPEC:    docs/llm-tuning/spec/00-environment.md
# SLICE:   00 — Technical Environment & Infrastructure
# LAYER:   INTERNAL
# ACs:     AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7
# DEPS:    None
# ---------------------------------------------------------------------------
import os
import subprocess
import pytest
from loguru import logger

# // Feature: Environment & Scaffold
# // Spec: docs/llm-tuning/spec/00-environment.md
# // Test Types Included: INTEGRATION
# // Last reviewed: 2026-04-08
# // Status: wip

def run_command(cmd):
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.returncode, result.stdout.strip(), result.stderr.strip()
    except Exception as e:
        return -1, "", str(e)

# [SPEC: 00-environment.md | AC-1 | INTERNAL]
# Purpose: Verify folder structure matches spec exactly.
def test_ac1_folder_structure():
    logger.info("Starting test for AC-1: Folder structure matches spec")
    required_dirs = [
        "data/raw", "data/cleaned", "data/sft", "data/dpo", "data/hitl",
        "configs", "notebooks", "src", "evals", "report",
        "docs/llm-tuning/evals/fixtures", "docs/llm-tuning/evals/results"
    ]
    for d in required_dirs:
        assert os.path.isdir(d), f"Directory missing: {d}"
        logger.info(f"Verified directory: {d}")
    logger.success("AC-1 PASSED")

# [SPEC: 00-environment.md | AC-2 | INTERNAL]
# Purpose: Verify requirements.txt exists and contains expected packages.
def test_ac2_requirements_exists():
    logger.info("Starting test for AC-2: requirements.txt exists")
    assert os.path.isfile("requirements.txt")
    with open("requirements.txt", "r") as f:
        content = f.read()
        assert "transformers" in content
        assert "fastapi" in content
    logger.success("AC-2 PASSED")

# [SPEC: 00-environment.md | AC-3 | INTERNAL]
# Purpose: Verify ollama is reachable (Integration).
# @status: stable
def test_ac3_ollama_reachable():
    logger.info("Starting test for AC-3: Ollama reachable")
    rc, stdout, stderr = run_command("curl http://localhost:11434")
    assert rc == 0
    assert "Ollama is running" in stdout
    logger.success("AC-3 PASSED")

# [SPEC: 00-environment.md | AC-4 | INTERNAL]
# Purpose: Verify Docker services are reachable.
# @status: stable
def test_ac4_docker_reachable():
    logger.info("Starting test for AC-4: Docker reachable")
    rc, stdout, stderr = run_command("docker ps")
    assert rc == 0
    # Since the user started docker and we saw rag-ollama, we verify that
    assert "ollama" in stdout.lower()
    logger.success("AC-4 PASSED")

# [SPEC: 00-environment.md | AC-5 | INTERNAL]
# Purpose: Verify MLflow server is reachable.
# @status: stable
def test_ac5_mlflow_reachable():
    logger.info("Starting test for AC-5: MLflow reachable")
    rc, stdout, stderr = run_command("curl http://127.0.0.1:5000")
    assert rc == 0
    logger.success("AC-5 PASSED")

# [SPEC: 00-environment.md | AC-6 | INTERNAL]
# Purpose: Verify DVC is available and can init.
# @status: stable
def test_ac6_dvc_available():
    logger.info("Starting test for AC-6: DVC availability")
    # Run via python -m dvc as it might not be in PATH
    rc, stdout, stderr = run_command("python -m dvc --version")
    assert rc == 0
    logger.info(f"DVC version: {stdout}")
    logger.success("AC-6 PASSED")

# [SPEC: 00-environment.md | AC-7 | INTERNAL]
# Purpose: Verify node/npm availability for promptfoo.
def test_ac7_node_available():
    logger.info("Starting test for AC-7: Node/NPM availability")
    rc, stdout, stderr = run_command("node --version")
    assert rc == 0
    logger.info(f"Node version: {stdout}")
    logger.success("AC-7 PASSED")
