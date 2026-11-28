#!/usr/bin/env bash
set -e

echo "=========================================================="
echo " RBI Multimodal RAG: Full Automated Setup & Pipeline"
echo "=========================================================="

# 1. Detect or Create Python Virtual Environment (.venv)
VENV_DIR=".venv"
if [ ! -d "$VENV_DIR" ]; then
    echo -e "\n>>> [Step 1/8] Creating Python virtual environment in '$VENV_DIR'..."
    python3 -m venv "$VENV_DIR"
else
    echo -e "\n>>> [Step 1/8] Existing virtual environment found in '$VENV_DIR'."
fi

# 2. Activate Virtual Environment
echo ">>> [Step 2/8] Activating virtual environment..."
source "$VENV_DIR/bin/activate"

# 3. Upgrade pip and Install All Required Dependencies
echo -e "\n>>> [Step 3/8] Installing / verifying required libraries..."
# Upgrade pip, setuptools, and wheel first
python3 -m pip install --upgrade pip setuptools wheel --quiet
# Install requirements using the canonical package name: scikit-learn
python3 -m pip install --quiet \
    reportlab \
    python-pptx \
    pdfplumber \
    pypdf \
    pandas \
    numpy \
    scipy \
    scikit-learn \
    pytest \
    pytest-mock

echo "  -> Dependencies installed and verified."

# 4. Generate the 109 RBI Corpus Documents
echo -e "\n>>> [Step 4/8] Generating RBI multimodal corpus (PDFs + PPTXs + Ground-Truth)..."
python3 build_corpus.py

# 5. Run Multimodal Ingestion Parser
echo -e "\n>>> [Step 5/8] Ingesting and parsing into 'data/parsed_elements.json'..."
python3 phase1/parse_corpus.py

# 6. Run Pytest Suite
echo -e "\n>>> [Step 6/8] Executing test suite (13 unit tests)..."
python3 -m pytest -q phase4/tests

# 7. Run Retrieval Evaluation Harness (E3 and E6 Benchmarks)
echo -e "\n>>> [Step 7/8] Running retrieval benchmark across golden set..."
python3 phase4/evaluate.py \
    --retrieval-only \
    --e3 \
    --e6 \
    --runs 5 \
    --top-k 10 \
    --output-dir output/phase4

# 8. Update Report Markdown Tables
echo -e "\n>>> [Step 8/8] Updating docs/phase4_report.md..."
python3 phase4/make_report_tables.py docs/phase4_report.md

# Final Verification Summary
echo -e "\n=========================================================="
echo " PIPELINE COMPLETE! Verification Summary:"
echo "=========================================================="
python3 -c "
import json
with open('output/phase4/retrieval_metrics.json') as f:
    m = json.load(f)
full = m.get('full', {})
print(f\"  • Recall@10: {full.get('recall_at_10', 0):.6f}\")
print(f\"  • MRR:       {full.get('mrr', 0):.6f}\")
print(f\"  • nDCG@10:   {full.get('ndcg_at_10', 0):.6f}\")
print(f\"  • P50 ms:    {full.get('p50_latency_ms', 0):.3f} ms\")
"
echo "=========================================================="