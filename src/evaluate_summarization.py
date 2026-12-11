"""
evaluate_summarization.py
-------------------------
Step 8 of the pipeline (Dec 11): ROUGE evaluation of TextRank vs DistilBART.

Reference summary = the abstract's CONCLUSION section (never shown to the
systems). For every document and system we compute ROUGE-1, ROUGE-2 and
ROUGE-L (precision, recall, F1) with Porter stemming (Google `rouge-score`).

Reported statistics
  * mean F1 with a 95% bootstrap confidence interval (2,000 resamples)
  * paired Wilcoxon signed-rank test between the two systems (same documents),
    because per-document ROUGE scores are paired and not normally distributed
  * summary length, compression ratio (summary words / input words) and the
    share of summary bigrams that do not occur in the input ("novel bigrams",
    a measure of how abstractive a system really is)

Outputs
  results/tables/rouge_per_doc.csv
  results/tables/rouge_results.csv / .md
  results/figures/rouge_comparison.png
  results/figures/rouge_l_distribution.png

Usage:
    python src/evaluate_summarization.py
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from rouge_score import rouge_scorer
from scipy.stats import wilcoxon

import config
from utils import read_jsonl, tokenize_with_offsets

METRICS = ["rouge1", "rouge2", "rougeL"]
PRETTY = {"rouge1": "ROUGE-1", "rouge2": "ROUGE-2", "rougeL": "ROUGE-L"}


def bootstrap_ci(values, n_boot=2000, seed=config.RANDOM_SEED):
    """95% percentile bootstrap confidence interval of the mean."""
    rng = np.random.default_rng(seed)
    v = np.asarray(values)
    means = rng.choice(v, size=(n_boot, len(v)), replace=True).mean(axis=1)
    return np.percentile(means, 2.5), np.percentile(means, 97.5)


def novel_bigram_ratio(summary: str, source: str) -> float:
    """Fraction of summary bigrams (lower-cased word tokens) absent from the source."""
    tok = lambda s: [t.lower() for t, _, _ in tokenize_with_offsets(s) if t.isalnum()]
    sb = list(zip(tok(summary), tok(summary)[1:]))
    src = set(zip(tok(source), tok(source)[1:]))
    return sum(b not in src for b in sb) / len(sb) if sb else 0.0


def main() -> None:
    docs = {d["pmid"]: d for d in read_jsonl(config.PUBMED_JSONL)}
    scorer = rouge_scorer.RougeScorer(METRICS, use_stemmer=True)

    rows = []
    for system, fname in config.SUMMARY_SYSTEMS.items():
        path = config.PRED_DIR / fname
        if not path.exists():
            raise SystemExit(f"Missing {path}. Run the summarizers first.")
        for rec in read_jsonl(path):
            d = docs[rec["pmid"]]
            # rouge-score signature: score(target=reference, prediction=summary)
            sc = scorer.score(d["reference_summary"], rec["summary"])
            row = {"system": system, "pmid": rec["pmid"],
                   "summary_words": len(rec["summary"].split()),
                   "compression": len(rec["summary"].split()) / d["n_input_words"],
                   "novel_bigrams": novel_bigram_ratio(rec["summary"], d["input_text"])}
            for m in METRICS:
                row[f"{m}_p"], row[f"{m}_r"], row[f"{m}_f"] = (
                    sc[m].precision, sc[m].recall, sc[m].fmeasure)
            rows.append(row)

    per_doc = pd.DataFrame(rows)
    per_doc.to_csv(config.TABLE_DIR / "rouge_per_doc.csv", index=False)

    # --- aggregate table -----------------------------------------------------
    systems = list(config.SUMMARY_SYSTEMS)
    agg = []
    for system in systems:
        sub = per_doc[per_doc["system"] == system]
        row = {"system": system, "n_docs": len(sub)}
        for m in METRICS:
            lo, hi = bootstrap_ci(sub[f"{m}_f"])
            row[f"{PRETTY[m]} P"] = round(sub[f"{m}_p"].mean(), 4)
            row[f"{PRETTY[m]} R"] = round(sub[f"{m}_r"].mean(), 4)
            row[f"{PRETTY[m]} F1"] = round(sub[f"{m}_f"].mean(), 4)
            row[f"{PRETTY[m]} F1 95% CI"] = f"[{lo:.3f}, {hi:.3f}]"
        row["avg words"] = round(sub["summary_words"].mean(), 1)
        row["compression"] = round(sub["compression"].mean(), 3)
        row["novel bigrams"] = round(sub["novel_bigrams"].mean(), 3)
        agg.append(row)
    agg = pd.DataFrame(agg)
    agg.to_csv(config.TABLE_DIR / "rouge_results.csv", index=False)

    # --- paired significance test -------------------------------------------
    a = per_doc[per_doc["system"] == systems[0]].set_index("pmid")
    b = per_doc[per_doc["system"] == systems[1]].set_index("pmid").loc[a.index]
    tests = []
    for m in METRICS:
        stat, p = wilcoxon(a[f"{m}_f"], b[f"{m}_f"])
        tests.append({"metric": PRETTY[m],
                      f"mean diff ({systems[1]} - {systems[0]})":
                          round((b[f"{m}_f"] - a[f"{m}_f"]).mean(), 4),
                      f"{systems[1]} better on (docs)": int((b[f"{m}_f"] > a[f"{m}_f"]).sum()),
                      "Wilcoxon W": round(float(stat), 1), "p-value": round(float(p), 4)})
    tests = pd.DataFrame(tests)
    tests.to_csv(config.TABLE_DIR / "rouge_significance.csv", index=False)

    ref_words = np.mean([d["n_reference_words"] for d in docs.values()])
    with open(config.TABLE_DIR / "rouge_results.md", "w", encoding="utf-8") as f:
        f.write(f"# ROUGE results on {len(docs)} structured PubMed abstracts\n\n")
        f.write(f"Reference = CONCLUSION section (avg {ref_words:.1f} words). "
                f"F1 values are means over documents.\n\n")
        short = agg[["system"] + [f"{PRETTY[m]} F1" for m in METRICS]
                    + [f"{PRETTY[m]} F1 95% CI" for m in METRICS]
                    + ["avg words", "compression", "novel bigrams"]]
        f.write(short.to_markdown(index=False))
        f.write("\n\n## Precision / recall\n\n")
        f.write(agg[["system"] + [f"{PRETTY[m]} {x}" for m in METRICS for x in ("P", "R")]]
                .to_markdown(index=False))
        f.write("\n\n## Paired Wilcoxon signed-rank test\n\n")
        f.write(tests.to_markdown(index=False))
        f.write("\n")

    print(agg.to_string(index=False))
    print("\n" + tests.to_string(index=False))

    # --- figure 1: mean F1 with 95% CI ---------------------------------------
    fig, ax = plt.subplots(figsize=(7, 4))
    width = 0.38
    for i, system in enumerate(systems):
        sub = per_doc[per_doc["system"] == system]
        means = [sub[f"{m}_f"].mean() for m in METRICS]
        cis = [bootstrap_ci(sub[f"{m}_f"]) for m in METRICS]
        err = [[mu - lo for mu, (lo, hi) in zip(means, cis)],
               [hi - mu for mu, (lo, hi) in zip(means, cis)]]
        xs = np.arange(len(METRICS)) + (i - 0.5) * width
        bars = ax.bar(xs, means, width, yerr=err, capsize=4, label=system)
        ax.bar_label(bars, fmt="%.3f", fontsize=8, padding=6)
    ax.set_xticks(range(len(METRICS)), [PRETTY[m] for m in METRICS])
    ax.set_ylabel("F1 (mean, 95% bootstrap CI)")
    ax.set_title(f"Summarization ROUGE on {len(docs)} PubMed abstracts")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(config.FIG_DIR / "rouge_comparison.png", dpi=200)

    # --- figure 2: per-document ROUGE-L distribution ------------------------
    fig, ax = plt.subplots(figsize=(5.5, 4))
    data = [per_doc[per_doc["system"] == s]["rougeL_f"] for s in systems]
    ax.boxplot(data, showmeans=True)
    ax.set_xticks(range(1, len(systems) + 1), systems)
    for i, d in enumerate(data, start=1):
        ax.scatter(np.random.default_rng(0).normal(i, 0.04, len(d)), d, s=10, alpha=0.5)
    ax.set_ylabel("ROUGE-L F1 per document")
    ax.set_title("Per-document ROUGE-L")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(config.FIG_DIR / "rouge_l_distribution.png", dpi=200)
    print(f"\n[ROUGE] tables -> results/tables, figures -> results/figures")


if __name__ == "__main__":
    main()
