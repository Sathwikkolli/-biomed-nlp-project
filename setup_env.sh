#!/bin/bash
# ---------------------------------------------------------------------------
# setup_env.sh
# One-time environment setup on the UMich Great Lakes cluster.
# Run from the project root on a LOGIN node:   bash setup_env.sh
# Creates a conda env "biomednlp" with Python 3.11 (spaCy 3.7 needs <= 3.12).
# ---------------------------------------------------------------------------
set -eo pipefail

eval "$(conda shell.bash hook)"

if ! conda env list | grep -q "^biomednlp "; then
    conda create -y -n biomednlp python=3.11
fi
conda activate biomednlp

python -m pip install --upgrade pip
pip install -r requirements.txt

# SciSpaCy pretrained BC5CDR NER model (Chemical + Disease).
pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.4/en_ner_bc5cdr_md-0.5.4.tar.gz

# NLTK resources used later for sentence splitting / stopwords.
python -m nltk.downloader -q punkt punkt_tab stopwords

# Record the exact environment for reproducibility.
pip freeze > environment_freeze.txt
python --version
python -c "import spacy; nlp = spacy.load('en_ner_bc5cdr_md'); print('SciSpaCy model OK:', nlp.pipe_labels['ner'])"
echo "Environment ready. Activate it with: conda activate biomednlp"
