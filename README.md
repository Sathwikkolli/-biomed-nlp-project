# Biomedical Text Summarization and Medical Entity Extraction Using Pretrained NLP Models

Individual final project for a graduate NLP course. The pipeline extracts CHEMICAL and DISEASE entities from biomedical abstracts. It will also summarize structured PubMed abstracts and check whether the summaries keep the medical entities and stay factually consistent.

## Status

| Date | Milestone | Status |
|------|-----------|--------|
| Dec 7 | Scope confirmed, datasets downloaded, environment set up | code ready |
| Dec 8 | Preprocessing and dictionary-based entity extraction | code ready |
| Dec 9 | Pretrained NER (SciSpaCy) and preliminary evaluation | code ready |
| Dec 10 | Extractive (TextRank) and abstractive (DistilBART) summarization | to do |
| Dec 11 | ROUGE evaluation and comparative results | to do |
| Dec 12 | Entity preservation, factual consistency and error analysis | to do |
| Dec 13–14 | Report, slides, presentation and reproducibility check | to do |

## Datasets

| Dataset | Use | Source | Sample |
|---------|-----|--------|--------|
| **BC5CDR** (BioCreative V CDR) | Entity extraction | [CDR_Data.zip](https://github.com/JHnlp/BioCreative-V-CDR-Corpus) · [BioCreative V](https://biocreative.bioinformatics.udel.edu/tasks/biocreative-v/track-3-cdr/) | Train and Dev (1,000 abstracts) build the dictionary; **100 Test abstracts** chosen at random with seed 42 are used for evaluation |
| **PubMed structured abstracts** | Summarization | NCBI E-utilities (query in `src/config.py`) | **50** randomized controlled trial abstracts with a CONCLUSION(S) section; the PMIDs are listed in `data/pubmed_pmids.txt` |

- Entity extraction is evaluated only on the **Test** split, because the SciSpaCy model was trained on the BC5CDR training data.
- For summarization, the **Conclusion** section is the reference summary and is **left out of the model input**.

## Methods

**Entity extraction**
1. **Dictionary baseline** (`src/dictionary_ner.py`)
   - The lexicon is built from the gold mentions in BC5CDR Train and Dev.
   - Each entry gets its majority type.
   - Noise filters drop short entries, numbers, stopwords and entries with an ambiguous type.
   - Matching scans the tokens case-insensitively and takes the longest match first.
2. **Pretrained model** (`src/pretrained_ner.py`)
   - SciSpaCy `en_ner_bc5cdr_md` v0.5.4, used without fine-tuning.
3. **Evaluation** (`src/evaluate_ner.py`)
   - Entity-level precision, recall and F1 for each type and micro-averaged.
   - Two matching modes:
     - **strict**: exact span and type
     - **lenient**: overlapping span with the same type
   - Errors are sorted into these categories: type errors, boundary errors, spurious predictions and missed entities.

## Repository layout

```
├── src/
│   ├── config.py           # all paths and experiment settings
│   ├── utils.py            # JSONL I/O and tokenizer
│   ├── download_data.py    # Dec 7: BC5CDR and PubMed download
│   ├── preprocess.py       # Dec 8: parsing, validation, sampling
│   ├── dictionary_ner.py   # Dec 8: dictionary baseline
│   ├── pretrained_ner.py   # Dec 9: SciSpaCy NER
│   └── evaluate_ner.py     # Dec 9: P/R/F1 and error analysis
├── jobs/run_ner.sbatch     # Slurm job for Great Lakes
├── data/
│   ├── raw/                # downloads (git-ignored, re-created by the script)
│   ├── processed/          # cleaned JSONL, dictionary, dataset statistics
│   └── pubmed_pmids.txt    # exact PubMed sample, for reproducibility
├── results/
│   ├── predictions/        # system outputs
│   ├── tables/             # CSV and Markdown results, error lists
│   └── figures/            # charts
├── requirements.txt
└── setup_env.sh
```

## How to run (UMich Great Lakes)

```bash
# 1. One-time setup on a login node: conda env "biomednlp" (Python 3.11), packages, SciSpaCy model
bash setup_env.sh

# 2. Download the data on a login node (needs internet)
eval "$(conda shell.bash hook)" && conda activate biomednlp
python src/download_data.py

# 3. Run the experiments as a batch job
#    (account hafiz1, partition standard)
sbatch jobs/run_ner.sbatch
squeue -u $USER                 # check the job
cat biomed_ner-<JOBID>.log      # view the output
```

To run locally, use Python 3.11. Install the packages with `pip install -r requirements.txt` and install the model from the URL in `setup_env.sh`. Then run the scripts in `jobs/run_ner.sbatch` in order.

## Outputs

- `results/tables/ner_results.md`: the main P/R/F1 table
- `results/tables/ner_error_summary.csv`: error counts by category
- `results/tables/ner_errors_*.csv`: every error, with its surrounding text
- `results/tables/ner_top_errors.md`: the most frequent missed and spurious mentions
- `results/figures/ner_f1_comparison.png`: F1 comparison chart
- `data/processed/dataset_stats.json`: dataset statistics

## Dependencies

- Python 3.11
- spaCy 3.7.5 with SciSpaCy `en_ner_bc5cdr_md` 0.5.4
- pandas, matplotlib
- For summarization: transformers, torch, rouge-score, networkx

`setup_env.sh` writes the exact package versions to `environment_freeze.txt`.
