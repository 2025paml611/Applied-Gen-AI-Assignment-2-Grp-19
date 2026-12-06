#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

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

# 3. Install project dependencies
echo -e "\n>>> [Step 3/8] Installing / verifying required libraries..."
python3 -m pip install -r requirements.txt

echo "  -> Dependencies installed and verified."

# 4. Generate the 109 RBI Corpus Documents
echo -e "\n>>> [Step 4/8] Generating RBI multimodal corpus (PDFs + PPTXs + Ground-Truth)..."
python3 scripts/build_corpus.py

# 5. Run Multimodal Ingestion Parser
echo -e "\n>>> [Step 5/8] Ingesting and parsing into 'data/parsed_elements.json'..."
python3 phase1/parse_corpus.py

# 6. Run the test suite
echo -e "\n>>> [Step 6/8] Executing the test suite..."
python3 -m pytest -q tests

# 7. Run Retrieval Evaluation Harness (E3 and E6 Benchmarks)
echo -e "\n>>> [Step 7/8] Running retrieval benchmark across golden set..."
python3 phase4/evaluate.py \
    --retrieval-only \
    --e3 \
    --e6 \
    --runs 5 \
    --top-k 10 \
    --output-dir artifacts/benchmarks/current/phase4

# 8. Update Report Markdown Tables
echo -e "\n>>> [Step 8/8] Updating docs/reports/phase4_report.md..."
python3 phase4/make_report_tables.py

# Final Verification Summary
echo -e "\n=========================================================="
echo " PIPELINE COMPLETE! Verification Summary:"
echo "=========================================================="
python3 -c "
import json
with open('artifacts/benchmarks/current/phase4/retrieval_metrics.json') as f:
    m = json.load(f)
full = m.get('full', {})
print(f\"  • Recall@10: {full.get('recall_at_10', 0):.6f}\")
print(f\"  • MRR:       {full.get('mrr', 0):.6f}\")
print(f\"  • nDCG@10:   {full.get('ndcg_at_10', 0):.6f}\")
print(f\"  • P50 ms:    {full.get('p50_latency_ms', 0):.3f} ms\")
"
echo "=========================================================="