# Biomedical Text Summarization and Medical Entity Extraction Using Pretrained NLP Models

Individual final project for a graduate NLP course. The pipeline:

1. extracts CHEMICAL and DISEASE entities from BC5CDR abstracts with a dictionary baseline and a pretrained SciSpaCy model;
2. summarizes structured PubMed abstracts with TextRank (extractive) and DistilBART (abstractive);
3. checks whether the summaries keep the medical entities of the source and whether they introduce unsupported entities, numbers or claims.

## Datasets

| Dataset | Use | Source | Sample |
|---------|-----|--------|--------|
| **BC5CDR** (BioCreative V CDR) | Entity extraction | [CDR_Data.zip](https://github.com/JHnlp/BioCreative-V-CDR-Corpus) · [BioCreative V](https://biocreative.bioinformatics.udel.edu/tasks/biocreative-v/track-3-cdr/) | Train + Dev (1,000 abstracts) build the dictionary; **100 Test abstracts** (seed 42) are used for evaluation |
| **PubMed structured abstracts** | Summarization | NCBI E-utilities (query in `src/config.py`) | **50** randomized controlled trial abstracts with a CONCLUSION(S) section; PMIDs in `data/pubmed_pmids.txt` |

- Entity extraction is evaluated only on the **Test** split, because the SciSpaCy model was trained on the BC5CDR training data.
- For summarization, the **Conclusion** section is the reference summary and is **excluded from the model input**.
- Raw downloads are not stored in the repository; `src/download_data.py` re-creates them. Processed samples are in `data/processed/`.

## Methods

**Entity extraction**
- `src/dictionary_ner.py`: lexicon from BC5CDR Train + Dev gold mentions (majority type, noise filters), case-insensitive longest-match-first matching.
- `src/pretrained_ner.py`: SciSpaCy `en_ner_bc5cdr_md` v0.5.4, no fine-tuning.
- `src/evaluate_ner.py`: entity-level precision, recall and F1 per type and micro-averaged, with strict (exact span + type) and lenient (overlap + type) matching; error categories (type, boundary, spurious, missed).

**Summarization**
- `src/textrank_summarizer.py`: TextRank implemented from scratch (TF-IDF sentence vectors, cosine-similarity graph, weighted PageRank), 60-word budget, sentences kept in original order.
- `src/abstractive_summarizer.py`: `sshleifer/distilbart-cnn-12-6`, beam search (4 beams), 30–96 tokens, no fine-tuning.
- `src/evaluate_summarization.py`: ROUGE-1/2/L (precision, recall, F1) with stemming, 95% bootstrap confidence intervals, paired Wilcoxon signed-rank test, summary length, compression and novel-bigram ratio.

**Entity preservation and factual consistency**
- `src/entity_consistency.py`: SciSpaCy entities in source, reference and summaries; entity support (share of summary entities found in the source), source coverage, reference-entity recall, numbers not in the source, and flagged sentences that may hold unsupported claims.
- `src/manual_eval.py`: blind A/B manual evaluation of 12 documents (faithfulness, main finding, unsupported claims, omissions, readability).

## Repository layout

```
├── src/
│   ├── config.py                  # all paths and experiment settings
│   ├── utils.py                   # JSONL I/O and tokenizer
│   ├── download_data.py           # BC5CDR and PubMed download
│   ├── preprocess.py              # parsing, validation, sampling
│   ├── dictionary_ner.py          # dictionary baseline
│   ├── pretrained_ner.py          # SciSpaCy NER
│   ├── evaluate_ner.py            # NER P/R/F1 and error analysis
│   ├── textrank_summarizer.py     # extractive baseline
│   ├── abstractive_summarizer.py  # DistilBART
│   ├── evaluate_summarization.py  # ROUGE + significance
│   ├── entity_consistency.py      # entity preservation, factual checks
│   └── manual_eval.py             # blind manual evaluation
├── jobs/
│   ├── run_ner.sbatch             # entity extraction experiments
│   └── run_summarization.sbatch   # summarization experiments
├── data/
│   ├── processed/                 # cleaned JSONL, dictionary, dataset statistics
│   └── pubmed_pmids.txt           # exact PubMed sample
├── results/
│   ├── predictions/               # system outputs
│   ├── tables/                    # CSV / Markdown results and error lists
│   ├── figures/                   # charts
│   └── manual_eval/               # evaluation packet, completed sheet, blind key
├── requirements.txt
├── environment_freeze.txt         # exact package versions used
└── setup_env.sh
```

## How to run (UMich Great Lakes)

```bash
# 1. One-time setup on a login node: conda env "biomednlp" (Python 3.11)
bash setup_env.sh
eval "$(conda shell.bash hook)" && conda activate biomednlp

# 2. Downloads on a login node (need internet)
python src/download_data.py                          # datasets
python src/abstractive_summarizer.py --download-only # DistilBART weights

# 3. Experiments (account hafiz1, partition standard)
sbatch jobs/run_ner.sbatch            # ~1 min
sbatch jobs/run_summarization.sbatch  # ~10 min on CPU
squeue -u $USER

# 4. Manual evaluation: read results/manual_eval/manual_eval_packet.md,
#    fill results/manual_eval/manual_eval_sheet.csv, then
python src/manual_eval.py analyze
```

To run elsewhere, use Python 3.11, `pip install -r requirements.txt`, install the SciSpaCy model from the URL in `setup_env.sh`, and run the scripts in the order listed in the two `.sbatch` files.

## Main outputs

| File | Content |
|------|---------|
| `results/tables/ner_results.md` | NER precision / recall / F1 |
| `results/tables/ner_error_summary.csv`, `ner_top_errors.md`, `ner_errors_*.csv` | NER error analysis |
| `results/tables/rouge_results.md` | ROUGE scores, confidence intervals, significance test |
| `results/tables/entity_consistency.md`, `entity_consistency_examples.md` | entity preservation and factual-consistency checks |
| `results/tables/manual_eval_results.md` | manual evaluation summary |
| `results/figures/*.png` | all charts |
| `data/processed/dataset_stats.json` | dataset statistics |
