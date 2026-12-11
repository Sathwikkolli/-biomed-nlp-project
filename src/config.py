"""
config.py
---------
Central configuration for the Biomedical Text Summarization and Medical Entity
Extraction project. Every script imports its paths and experiment settings from
here so that the whole pipeline is reproducible from a single place.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Directory layout
# ---------------------------------------------------------------------------
# PROJECT_ROOT is the repository root (the parent of the src/ directory).
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"              # untouched downloads (not committed to git)
PROCESSED_DIR = DATA_DIR / "processed"  # cleaned, sampled data used by experiments

RESULTS_DIR = PROJECT_ROOT / "results"
PRED_DIR = RESULTS_DIR / "predictions"  # system outputs (JSONL)
TABLE_DIR = RESULTS_DIR / "tables"      # CSV / Markdown evaluation tables
FIG_DIR = RESULTS_DIR / "figures"       # PNG charts

for _d in (RAW_DIR, PROCESSED_DIR, PRED_DIR, TABLE_DIR, FIG_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Reproducibility
# ---------------------------------------------------------------------------
RANDOM_SEED = 42

# ---------------------------------------------------------------------------
# BC5CDR (entity extraction) settings
# ---------------------------------------------------------------------------
# The BioCreative V CDR corpus is distributed as a zip containing PubTator
# files for the Training, Development and Test splits (500 abstracts each).
# We try several public mirrors in order; the first that works is used.
BC5CDR_URLS = [
    "https://github.com/JHnlp/BioCreative-V-CDR-Corpus/raw/master/CDR_Data.zip",
    "https://ftp.ncbi.nlm.nih.gov/pub/lu/BC5CDR/CDR_Data.zip",
]
BC5CDR_ZIP = RAW_DIR / "CDR_Data.zip"
BC5CDR_EXTRACT_DIR = RAW_DIR / "bc5cdr"

# Number of TEST abstracts sampled for evaluation (assignment: 50-100).
# The test split is used because the SciSpaCy BC5CDR model was trained on the
# training split; evaluating on training documents would inflate its scores.
N_NER_DOCS = 100

# Entity types annotated in BC5CDR. We normalise every label to upper case.
ENTITY_TYPES = ("CHEMICAL", "DISEASE")

# Processed files
BC5CDR_TRAIN_JSONL = PROCESSED_DIR / "bc5cdr_train_dev.jsonl"   # dictionary source
BC5CDR_EVAL_JSONL = PROCESSED_DIR / "bc5cdr_test_sample.jsonl"  # evaluation sample
DICTIONARY_TSV = PROCESSED_DIR / "medical_dictionary.tsv"

# ---------------------------------------------------------------------------
# Dictionary baseline settings
# ---------------------------------------------------------------------------
DICT_MIN_CHARS = 3        # ignore very short dictionary entries (e.g. "a", "Ca")
DICT_MIN_TYPE_RATIO = 0.6 # drop strings whose majority type is too ambiguous

# ---------------------------------------------------------------------------
# Pretrained NER model (SciSpaCy)
# ---------------------------------------------------------------------------
SCISPACY_MODEL = "en_ner_bc5cdr_md"
SCISPACY_MODEL_URL = (
    "https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.4/"
    "en_ner_bc5cdr_md-0.5.4.tar.gz"
)

# ---------------------------------------------------------------------------
# PubMed structured abstracts (summarization) settings
# ---------------------------------------------------------------------------
EUTILS_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
# A topic-diverse query restricted to randomized controlled trials, which
# almost always have structured abstracts (BACKGROUND/METHODS/RESULTS/CONCLUSIONS).
PUBMED_QUERY = (
    '("randomized controlled trial"[Publication Type]) AND english[Language] '
    'AND ("2019/01/01"[Date - Publication] : "2024/12/31"[Date - Publication]) '
    'AND (diabetes OR hypertension OR cancer OR asthma OR depression OR stroke)'
)
PUBMED_SEARCH_MAX = 400      # candidates fetched before filtering
N_SUMM_DOCS = 50             # assignment: 30-50 structured abstracts
PUBMED_RAW_DIR = RAW_DIR / "pubmed_xml"           # efetch XML batches
PUBMED_PMIDS_TXT = DATA_DIR / "pubmed_pmids.txt"   # committed, for reproducibility
PUBMED_RAW_DIR.mkdir(parents=True, exist_ok=True)
PUBMED_JSONL = PROCESSED_DIR / "pubmed_structured_sample.jsonl"

# Abstract length bounds (in words, excluding the conclusion) used for filtering
PUBMED_MIN_WORDS = 150
PUBMED_MAX_WORDS = 450

# ---------------------------------------------------------------------------
# Summarization settings (Dec 10-12)
# ---------------------------------------------------------------------------
# Extractive (TextRank): add top-ranked sentences until this many words are
# selected. 60 words is close to the average reference length (~43 words) plus
# a margin, and similar to the abstractive output length, so ROUGE is compared
# at comparable summary lengths.
TEXTRANK_WORD_BUDGET = 60
TEXTRANK_DAMPING = 0.85          # PageRank damping factor
TEXTRANK_MIN_SIM = 0.05          # drop graph edges with cosine similarity below this

# Abstractive model: DistilBART fine-tuned on CNN/DailyMail (used as-is, no fine-tuning)
ABSTRACTIVE_MODEL = "sshleifer/distilbart-cnn-12-6"
ABS_MIN_TOKENS = 30
ABS_MAX_TOKENS = 96
ABS_NUM_BEAMS = 4
ABS_BATCH_SIZE = 4

SUMMARY_SYSTEMS = {"TextRank": "summaries_textrank.jsonl",
                   "DistilBART": "summaries_distilbart.jsonl"}

# Manual evaluation
N_MANUAL_EVAL = 12               # assignment: at least 10 documents
MANUAL_EVAL_CSV = RESULTS_DIR / "manual_eval" / "manual_eval_sheet.csv"
MANUAL_EVAL_PACKET = RESULTS_DIR / "manual_eval" / "manual_eval_packet.md"
MANUAL_EVAL_CSV.parent.mkdir(parents=True, exist_ok=True)
