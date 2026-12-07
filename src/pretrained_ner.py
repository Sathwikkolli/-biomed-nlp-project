"""
pretrained_ner.py
-----------------
Step 4 of the pipeline (Dec 9): pretrained biomedical NER with SciSpaCy.

Model: en_ner_bc5cdr_md (SciSpaCy v0.5.4), a spaCy NER model trained on the
BC5CDR corpus that tags CHEMICAL and DISEASE entities. It was trained on the
BC5CDR training data, so we evaluate it only on the held-out TEST sample.

The model is used as-is (no fine-tuning), as allowed by the assignment.

Output
  results/predictions/scispacy.jsonl   one line per document, same format as
                                       the dictionary baseline

Usage:
    python src/pretrained_ner.py
"""

import time

import spacy

import config
from utils import read_jsonl, write_jsonl


def load_model():
    try:
        return spacy.load(config.SCISPACY_MODEL)
    except OSError:
        raise SystemExit(
            f"SciSpaCy model '{config.SCISPACY_MODEL}' is not installed. Run:\n"
            f"  pip install {config.SCISPACY_MODEL_URL}"
        )


def main() -> None:
    nlp = load_model()
    print(f"[SciSpaCy] Loaded {config.SCISPACY_MODEL} "
          f"(pipeline: {nlp.pipe_names}, labels: {nlp.pipe_labels.get('ner')})")

    docs = read_jsonl(config.BC5CDR_EVAL_JSONL)
    t0 = time.time()
    preds = []
    # nlp.pipe processes documents in batches (faster than one-by-one calls).
    for doc, sp in zip(docs, nlp.pipe((d["text"] for d in docs), batch_size=16)):
        ents = [{"start": e.start_char, "end": e.end_char, "text": e.text,
                 "type": e.label_.upper()}
                for e in sp.ents if e.label_.upper() in config.ENTITY_TYPES]
        preds.append({"pmid": doc["pmid"], "entities": ents})
    elapsed = time.time() - t0

    out = config.PRED_DIR / "scispacy.jsonl"
    write_jsonl(preds, out)
    n = sum(len(p["entities"]) for p in preds)
    print(f"[SciSpaCy] {n} entities predicted on {len(preds)} docs in {elapsed:.1f}s -> "
          f"{out.relative_to(config.PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
