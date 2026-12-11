"""
entity_consistency.py
---------------------
Step 9 of the pipeline (Dec 12): medical entity preservation and automatic
factual-consistency checks for the generated summaries.

For every document we run the SciSpaCy BC5CDR model on
  (a) the model input (source), (b) the reference conclusion, and
  (c) each system summary,
and compare the CHEMICAL / DISEASE entities.

Entity matching uses a normalised surface form (lower case, collapsed
whitespace, surrounding punctuation stripped). An entity counts as "present"
in a text if its normalised form occurs there as a whole-word string. Using
the text itself, and not only the NER output, avoids counting an entity as
missing just because the NER model failed to tag it a second time.

Metrics per document and system
  entity_support      share of summary entities that occur in the source.
                      1 - entity_support = rate of NEWLY INTRODUCED entities.
  source_coverage     share of source entities that occur in the summary.
  reference_recall    share of reference (conclusion) entities that occur in
                      the summary: are the clinically key entities kept?
  unsupported_numbers numbers in the summary that never occur in the source
                      (dosages, percentages, p-values made up or altered).
  flagged_sentences   summary sentences that contain an unsupported entity or
                      number, or whose content words are mostly absent from
                      the source (< 70% overlap). These are candidates for
                      UNSUPPORTED MEDICAL CLAIMS and are reviewed manually.

Outputs
  results/predictions/entities_summarization.jsonl   all entities per text
  results/tables/entity_consistency_per_doc.csv
  results/tables/entity_consistency.csv / .md
  results/tables/entity_consistency_examples.md      concrete error examples
  results/figures/entity_preservation.png

Usage:
    python src/entity_consistency.py
"""

import re
from typing import List, Set

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import spacy

import config
from textrank_summarizer import split_sentences
from utils import read_jsonl, write_jsonl

NUM_RE = re.compile(r"\d+(?:[.,]\d+)?")
STOP = {"the", "a", "an", "and", "or", "of", "in", "on", "to", "for", "with", "was",
        "were", "is", "are", "be", "been", "by", "at", "as", "that", "this", "these",
        "from", "than", "not", "no", "it", "its", "their", "we", "our", "after",
        "between", "both", "which", "who", "had", "has", "have", "may", "can"}


# ---------------------------------------------------------------------------
# Normalisation and matching helpers
# ---------------------------------------------------------------------------
def norm(s: str) -> str:
    s = re.sub(r"\s+", " ", s.lower()).strip()
    return s.strip(".,;:()[]{}'\"")


def present(entity: str, text_norm: str) -> bool:
    """Whole-word, case-insensitive occurrence of `entity` in a normalised text."""
    if not entity:
        return False
    return re.search(r"(?<!\w)" + re.escape(entity) + r"(?!\w)", text_norm) is not None


def numbers(text: str) -> Set[str]:
    return {n.replace(",", ".") for n in NUM_RE.findall(text)}


def content_words(text: str) -> List[str]:
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP and len(w) > 2]


def extract(nlp, text: str) -> List[dict]:
    return [{"text": e.text, "norm": norm(e.text), "type": e.label_.upper()}
            for e in nlp(text).ents]


def safe_ratio(num, den):
    return num / den if den else np.nan


# ---------------------------------------------------------------------------
def analyse(summary: str, source: str, reference: str, ents: dict) -> dict:
    src_n, sum_n = norm(source), norm(summary)
    src_set = {e["norm"] for e in ents["source"]}
    ref_set = {e["norm"] for e in ents["reference"]}
    sum_set = {e["norm"] for e in ents["summary"]}

    supported = {e for e in sum_set if e in src_set or present(e, src_n)}
    unsupported = sorted(sum_set - supported)
    covered_src = {e for e in src_set if present(e, sum_n)}
    kept_ref = {e for e in ref_set if present(e, sum_n)}
    missing_ref = sorted(ref_set - kept_ref)
    new_nums = sorted(numbers(summary) - numbers(source))

    # Sentence-level flags for possibly unsupported claims
    src_words = set(content_words(source))
    flagged = []
    for sent in split_sentences(summary):
        cw = content_words(sent)
        overlap = safe_ratio(sum(w in src_words for w in cw), len(cw))
        reasons = []
        if any(present(u, norm(sent)) for u in unsupported):
            reasons.append("unsupported entity")
        if numbers(sent) - numbers(source):
            reasons.append("unsupported number")
        if cw and overlap < 0.7:
            reasons.append(f"low source overlap ({overlap:.2f})")
        if reasons:
            flagged.append({"sentence": sent, "reasons": reasons})

    return {
        "n_source_entities": len(src_set),
        "n_reference_entities": len(ref_set),
        "n_summary_entities": len(sum_set),
        "entity_support": safe_ratio(len(supported), len(sum_set)),
        "source_coverage": safe_ratio(len(covered_src), len(src_set)),
        "reference_recall": safe_ratio(len(kept_ref), len(ref_set)),
        "n_unsupported_entities": len(unsupported),
        "unsupported_entities": unsupported,
        "missing_reference_entities": missing_ref,
        "n_unsupported_numbers": len(new_nums),
        "unsupported_numbers": new_nums,
        "n_flagged_sentences": len(flagged),
        "flagged_sentences": flagged,
    }


def main() -> None:
    nlp = spacy.load(config.SCISPACY_MODEL)
    docs = read_jsonl(config.PUBMED_JSONL)
    summaries = {s: {r["pmid"]: r["summary"] for r in read_jsonl(config.PRED_DIR / f)}
                 for s, f in config.SUMMARY_SYSTEMS.items()}

    rows, ent_records = [], []
    for d in docs:
        base = {"source": extract(nlp, d["input_text"]),
                "reference": extract(nlp, d["reference_summary"])}
        ent_rec = {"pmid": d["pmid"], **base}
        # Reference itself as a sanity row: how many conclusion entities are
        # not in the input? (Authors may introduce new terms legitimately.)
        ref_vs_src = analyse(d["reference_summary"], d["input_text"], d["reference_summary"],
                             {**base, "summary": base["reference"]})
        rows.append({"system": "Reference (conclusion)", "pmid": d["pmid"], **ref_vs_src})
        for system, by_pmid in summaries.items():
            s = by_pmid[d["pmid"]]
            ents = {**base, "summary": extract(nlp, s)}
            ent_rec[system] = ents["summary"]
            rows.append({"system": system, "pmid": d["pmid"], "summary": s,
                         **analyse(s, d["input_text"], d["reference_summary"], ents)})
        ent_records.append(ent_rec)

    write_jsonl(ent_records, config.PRED_DIR / "entities_summarization.jsonl")
    per_doc = pd.DataFrame(rows)
    per_doc.to_csv(config.TABLE_DIR / "entity_consistency_per_doc.csv", index=False)

    # --- aggregate -----------------------------------------------------------
    order = ["Reference (conclusion)"] + list(config.SUMMARY_SYSTEMS)
    agg = (per_doc.groupby("system")
           .agg(docs=("pmid", "count"),
                avg_summary_entities=("n_summary_entities", "mean"),
                entity_support=("entity_support", "mean"),
                source_coverage=("source_coverage", "mean"),
                reference_recall=("reference_recall", "mean"),
                total_unsupported_entities=("n_unsupported_entities", "sum"),
                docs_with_unsupported_entity=("n_unsupported_entities", lambda x: int((x > 0).sum())),
                total_unsupported_numbers=("n_unsupported_numbers", "sum"),
                docs_with_flagged_sentence=("n_flagged_sentences", lambda x: int((x > 0).sum())))
           .reindex(order).round(3).reset_index())
    agg.to_csv(config.TABLE_DIR / "entity_consistency.csv", index=False)
    with open(config.TABLE_DIR / "entity_consistency.md", "w", encoding="utf-8") as f:
        f.write(f"# Entity preservation and factual-consistency checks ({len(docs)} docs)\n\n")
        f.write("entity_support = share of summary entities found in the source; "
                "source_coverage = share of source entities kept; reference_recall = share "
                "of conclusion entities kept. The Reference row compares the authors' own "
                "conclusion with the input, as a point of comparison.\n\n")
        f.write(agg.to_markdown(index=False))
        f.write("\n")
    print(agg.to_string(index=False))

    # --- concrete examples for the error analysis ---------------------------
    lines = ["# Entity / factual-consistency examples\n"]
    for system in config.SUMMARY_SYSTEMS:
        sub = per_doc[per_doc["system"] == system]
        lines.append(f"## {system}\n")
        lines.append("### Newly introduced (unsupported) entities\n")
        ex = sub[sub["n_unsupported_entities"] > 0]
        lines += [f"- PMID {r.pmid}: {', '.join(r.unsupported_entities)}" for r in ex.itertuples()] or ["- none"]
        lines.append("\n### Numbers not found in the source\n")
        ex = sub[sub["n_unsupported_numbers"] > 0]
        lines += [f"- PMID {r.pmid}: {', '.join(r.unsupported_numbers)}" for r in ex.itertuples()] or ["- none"]
        lines.append("\n### Flagged sentences (possible unsupported claims)\n")
        for r in sub[sub["n_flagged_sentences"] > 0].itertuples():
            for fs in r.flagged_sentences:
                lines.append(f"- PMID {r.pmid} [{'; '.join(fs['reasons'])}]: \"{fs['sentence']}\"")
        lines.append("\n### Reference entities most often missing\n")
        miss = pd.Series([e for lst in sub["missing_reference_entities"] for e in lst]).value_counts()
        lines += [f"- {e}: {n} docs" for e, n in miss.head(15).items()] or ["- none"]
        lines.append("")
    (config.TABLE_DIR / "entity_consistency_examples.md").write_text("\n".join(lines), encoding="utf-8")

    # --- figure --------------------------------------------------------------
    metrics = ["entity_support", "source_coverage", "reference_recall"]
    labels = ["Entity support\n(precision vs source)", "Source entity\ncoverage",
              "Reference (conclusion)\nentity recall"]
    systems = list(config.SUMMARY_SYSTEMS)
    fig, ax = plt.subplots(figsize=(8, 4))
    width = 0.38
    for i, s in enumerate(systems):
        vals = [agg.loc[agg["system"] == s, m].iloc[0] for m in metrics]
        bars = ax.bar(np.arange(len(metrics)) + (i - 0.5) * width, vals, width, label=s)
        ax.bar_label(bars, fmt="%.2f", fontsize=8, padding=2)
    ax.set_xticks(range(len(metrics)), labels)
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Mean over documents")
    ax.set_title("Medical entity preservation in summaries")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(config.FIG_DIR / "entity_preservation.png", dpi=200)
    print("[Entities] tables -> results/tables, figure -> results/figures/entity_preservation.png")


if __name__ == "__main__":
    main()
