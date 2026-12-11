#!/bin/bash
# ---------------------------------------------------------------------------
# run_summarization.sbatch  --  Dec 10-12 experiments on Great Lakes
# TextRank -> DistilBART -> ROUGE -> entity preservation -> manual-eval packet.
#
# Before submitting, cache the DistilBART model on a LOGIN node:
#   python src/abstractive_summarizer.py --download-only
# Submit from the project root:   sbatch jobs/run_summarization.sbatch
# ---------------------------------------------------------------------------
#SBATCH --job-name=biomed_summ
#SBATCH --account=hafiz1
#SBATCH --partition=standard
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=01:00:00
#SBATCH --output=%x-%j.log

set -eo pipefail
cd "$SLURM_SUBMIT_DIR"

eval "$(conda shell.bash hook)"
conda activate biomednlp
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
export HF_HUB_OFFLINE=1          # model was cached on the login node

echo "=== Job $SLURM_JOB_ID on $(hostname) at $(date) ==="

echo "=== 1. TextRank extractive summarization ==="
python src/textrank_summarizer.py

echo "=== 2. DistilBART abstractive summarization ==="
python src/abstractive_summarizer.py

echo "=== 3. ROUGE evaluation ==="
python src/evaluate_summarization.py

echo "=== 4. Entity preservation + factual consistency ==="
python src/entity_consistency.py

echo "=== 5. Manual-evaluation packet ==="
python src/manual_eval.py prepare

echo "=== Done at $(date) ==="
