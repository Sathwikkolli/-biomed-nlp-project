"""
evaluate_ner.py
---------------
Step 5 of the pipeline (Dec 9): entity-level evaluation and preliminary error
analysis for the dictionary baseline and the SciSpaCy model.

Metrics (computed per entity type and micro-averaged over all types)
  * STRICT  : a prediction is correct only if start, end AND type all match a
              gold entity exactly.
  * LENIENT : a prediction is correct if it OVERLAPS an unmatched gold entity
              of the same type (one-to-one matching). This shows how many
              errors are only boundary disagreements.
  Precision = TP / (TP + FP), Recall = TP / (TP + FN), F1 = harmonic mean.

Error categories (relative to STRICT matching)
  False positives
    type_error      : exact gold span exists but with a different type
    boundary_error  : overlaps a gold entity of the same type, wrong boundaries
    boundary+type   : overlaps a gold entity of a different type
    spurious        : overlaps no gold entity at all
  False negatives
    partially_found : some prediction overlaps it (boundary/type problem)
    missed          : no prediction touches it

Outputs
  results/tables/ner_results.csv / .md        P/R/F1 table
  results/tables/ner_error_summary.csv        counts per error category
  results/tables/ner_errors_<system>.csv      every error with context
  results/tables/ner_top_errors.md            most frequent FP/FN mentions
  results/figures/ner_f1_comparison.png       bar chart

Usage:
    python src/evaluate_ner.py
"""

import csv
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")  # no display on the cluster
import matplotlib.pyplot as plt
import pandas as pd

import config
from utils import read_jsonl

SYSTEMS = {"Dictionary": "dictionary.jsonl", "SciSpaCy": "scispacy.jsonl"}
TYPES = list(config.ENTITY_TYPES) + ["ALL"]


# ---------------------------------------------------------------------------
# Matching helpers
# ---------------------------------------------------------------------------
def overlaps(a: dict, b: dict) -> bool:
    return a["start"] < b["end"] and b["start"] < a["end"]


def prf(tp: int, fp: int, fn: int):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def strict_counts(gold, pred, etype):
    """TP/FP/FN for exact span + type match, restricted to `etype` (or ALL)."""
    sel = lambda ents: {(e["start"], e["end"], e["type"]) for e in ents
                        if etype == "ALL" or e["type"] == etype}
    g, p = sel(gold), sel(pred)
    tp = len(g & p)
    return tp, len(p) - tp, len(g) - tp


def lenient_counts(gold, pred, etype):
    """TP/FP/FN where an overlapping same-type span counts (one-to-one)."""
    g = [e for e in gold if etype == "ALL" or e["type"] == etype]
    p = [e for e in pred if etype == "ALL" or e["type"] == etype]
    used, tp = set(), 0
    for pe in sorted(p, key=lambda e: e["start"]):
        for gi, ge in enumerate(g):
            if gi not in used and ge["type"] == pe["type"] and overlaps(pe, ge):
                used.add(gi)
                tp += 1
                break
    return tp, len(p) - tp, len(g) - tp


# ---------------------------------------------------------------------------
# Error analysis
# ---------------------------------------------------------------------------
def context(text: str, start: int, end: int, width: int = 40) -> str:
    """Return the mention with surrounding text, mention marked with [[ ]]."""
    left = text[max(0, start - width):start]
    right = text[end:end + width]
    return f"...{left}[[{text[start:end]}]]{right}...".replace("\n", " ")


def categorize_errors(doc: dict, pred: list) -> list:
    gold = doc["entities"]
    gold_keys = {(e["start"], e["end"], e["type"]) for e in gold}
    pred_keys = {(e["start"], e["end"], e["type"]) for e in pred}
    rows = []

    # False positives
    for pe in pred:
        if (pe["start"], pe["end"], pe["type"]) in gold_keys:
            continue
        same_span = [g for g in gold if g["start"] == pe["start"] and g["end"] == pe["end"]]
        ov_same = [g for g in gold if overlaps(pe, g) and g["type"] == pe["type"]]
        ov_any = [g for g in gold if overlaps(pe, g)]
        if same_span:
            cat, g = "type_error", same_span[0]
        elif ov_same:
            cat, g = "boundary_error", ov_same[0]
        elif ov_any:
            cat, g = "boundary+type", ov_any[0]
        else:
            cat, g = "spurious", None
        rows.append({"pmid": doc["pmid"], "error": "FP", "category": cat,
                     "pred_text": pe["text"], "pred_type": pe["type"],
                     "gold_text": g["text"] if g else "", "gold_type": g["type"] if g else "",
                     "context": context(doc["text"], pe["start"], pe["end"])})

    # False negatives
    for ge in gold:
        if (ge["start"], ge["end"], ge["type"]) in pred_keys:
            continue
        ov = [p for p in pred if overlaps(p, ge)]
        rows.append({"pmid": doc["pmid"], "error": "FN",
                     "category": "partially_found" if ov else "missed",
                     "pred_text": ov[0]["text"] if ov else "", "pred_type": ov[0]["type"] if ov else "",
                     "gold_text": ge["text"], "gold_type": ge["type"],
                     "context": context(doc["text"], ge["start"], ge["end"])})
    return rows


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    docs = read_jsonl(config.BC5CDR_EVAL_JSONL)
    n_gold = Counter(e["type"] for d in docs for e in d["entities"])
    print(f"[Eval] {len(docs)} test documents, gold entities: {dict(n_gold)}")

    result_rows, error_summary, top_err_md = [], [], []

    for system, fname in SYSTEMS.items():
        path = config.PRED_DIR / fname
        if not path.exists():
            print(f"[Eval] Skipping {system}: {path.name} not found")
            continue
        preds = {p["pmid"]: p["entities"] for p in read_jsonl(path)}

        # --- scores ----------------------------------------------------------
        for mode, fn in (("strict", strict_counts), ("lenient", lenient_counts)):
            for etype in TYPES:
                tp = fp = fnn = 0
                for d in docs:
                    a, b, c = fn(d["entities"], preds.get(d["pmid"], []), etype)
                    tp, fp, fnn = tp + a, fp + b, fnn + c
                p, r, f = prf(tp, fp, fnn)
                result_rows.append({"system": system, "match": mode, "type": etype,
                                    "tp": tp, "fp": fp, "fn": fnn,
                                    "precision": round(p, 4), "recall": round(r, 4),
                                    "f1": round(f, 4)})

        # --- errors ----------------------------------------------------------
        errors = []
        for d in docs:
            errors.extend(categorize_errors(d, preds.get(d["pmid"], [])))
        err_path = config.TABLE_DIR / f"ner_errors_{system.lower()}.csv"
        with open(err_path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(errors[0].keys()) if errors else ["pmid"])
            w.writeheader()
            w.writerows(errors)
        cat_counts = Counter((e["error"], e["category"]) for e in errors)
        for (etype, cat), n in sorted(cat_counts.items()):
            error_summary.append({"system": system, "error": etype, "category": cat, "count": n})

        # Most frequent missed and spurious mentions (useful for the report)
        fn_top = Counter(e["gold_text"].lower() for e in errors if e["error"] == "FN").most_common(10)
        fp_top = Counter(e["pred_text"].lower() for e in errors if e["error"] == "FP").most_common(10)
        top_err_md.append(f"## {system}\n\n| Most frequent false negatives | n | "
                          f"Most frequent false positives | n |\n|---|---|---|---|")
        for i in range(max(len(fn_top), len(fp_top))):
            a = fn_top[i] if i < len(fn_top) else ("", "")
            b = fp_top[i] if i < len(fp_top) else ("", "")
            top_err_md.append(f"| {a[0]} | {a[1]} | {b[0]} | {b[1]} |")
        top_err_md.append("")

    if not result_rows:
        raise SystemExit("No predictions found. Run dictionary_ner.py and pretrained_ner.py first.")

    # --- write tables --------------------------------------------------------
    res = pd.DataFrame(result_rows)
    res.to_csv(config.TABLE_DIR / "ner_results.csv", index=False)
    with open(config.TABLE_DIR / "ner_results.md", "w", encoding="utf-8") as f:
        f.write(f"# NER results on {len(docs)} BC5CDR test abstracts\n\n")
        f.write(res.to_markdown(index=False))
        f.write("\n")
    pd.DataFrame(error_summary).to_csv(config.TABLE_DIR / "ner_error_summary.csv", index=False)
    (config.TABLE_DIR / "ner_top_errors.md").write_text("\n".join(top_err_md), encoding="utf-8")

    print("\n" + res.to_string(index=False))
    print("\n" + pd.DataFrame(error_summary).to_string(index=False))

    # --- figure: F1 per type, strict vs lenient ------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    systems = list(res["system"].unique())
    width = 0.8 / len(systems)
    for ax, mode in zip(axes, ("strict", "lenient")):
        sub = res[res["match"] == mode]
        for i, system in enumerate(systems):
            vals = [sub[(sub["system"] == system) & (sub["type"] == t)]["f1"].iloc[0] for t in TYPES]
            xs = [x + i * width - 0.4 + width / 2 for x in range(len(TYPES))]
            bars = ax.bar(xs, vals, width, label=system)
            ax.bar_label(bars, fmt="%.2f", fontsize=8, padding=2)
        ax.set_xticks(range(len(TYPES)), TYPES)
        ax.set_title(f"{mode.capitalize()} match")
        ax.set_ylim(0, 1.05)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("F1-score")
    axes[1].legend(frameon=False, loc="lower right")
    fig.suptitle(f"Entity extraction F1 on {len(docs)} BC5CDR test abstracts")
    fig.tight_layout()
    out = config.FIG_DIR / "ner_f1_comparison.png"
    fig.savefig(out, dpi=200)
    print(f"\n[Eval] Tables -> {config.TABLE_DIR.relative_to(config.PROJECT_ROOT)}, "
          f"figure -> {out.relative_to(config.PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
