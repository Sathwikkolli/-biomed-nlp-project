#!/bin/bash
# ---------------------------------------------------------------------------
# run_ner.sbatch  --  Dec 8-9 experiments on Great Lakes
# Preprocessing -> dictionary baseline -> SciSpaCy NER -> evaluation.
#
# Submit from the project root:   sbatch jobs/run_ner.sbatch
# Data must already be downloaded (python src/download_data.py on a login node).
# ---------------------------------------------------------------------------
#SBATCH --job-name=biomed_ner
#SBATCH --account=hafiz1
#SBATCH --partition=standard
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=00:30:00
#SBATCH --output=%x-%j.log

set -eo pipefail
cd "$SLURM_SUBMIT_DIR"

eval "$(conda shell.bash hook)"
conda activate biomednlp

echo "=== Job $SLURM_JOB_ID on $(hostname) at $(date) ==="
python --version

echo "=== 1. Preprocessing ==="
python src/preprocess.py

echo "=== 2. Dictionary-based NER ==="
python src/dictionary_ner.py

echo "=== 3. SciSpaCy pretrained NER ==="
python src/pretrained_ner.py

echo "=== 4. Evaluation + error analysis ==="
python src/evaluate_ner.py

echo "=== Done at $(date) ==="
