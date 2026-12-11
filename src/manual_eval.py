"""
manual_eval.py
--------------
Step 10 of the pipeline (Dec 12): blind manual evaluation of summaries.

  python src/manual_eval.py prepare
      Selects N_MANUAL_EVAL documents (seeded random sample) and writes
        results/manual_eval/manual_eval_packet.md   what the evaluator reads
        results/manual_eval/manual_eval_sheet.csv   where scores are entered
        results/manual_eval/blind_key.csv           which system is A / B
      For each document the TextRank and DistilBART summaries are shown as
      "Summary A" and "Summary B" in a random order, so the evaluator does not
      know which system wrote which summary (reduces bias).

  python src/manual_eval.py analyze
      Reads the completed sheet, un-blinds it with the key and writes
        results/tables/manual_eval_results.csv / .md

Rubric (also printed in the packet)
  faithfulness  1-5  5 = every statement supported by the source;
                     3 = minor imprecision or small unsupported detail;
                     1 = major fabricated or contradicting claim
  main_finding  0-2  2 = main result/conclusion conveyed, 1 = partly, 0 = missing
  unsupported_claim  Y/N  any medical claim not supported by the source
  omission           Y/N  a key entity/result from the reference conclusion is missing
  readability   1-5  fluency and coherence
  notes              free text: describe errors (used in the error analysis)
"""

import random
import sys

import pandas as pd

import config
from utils import read_jsonl

KEY_CSV = config.MANUAL_EVAL_CSV.parent / "blind_key.csv"
SCORE_COLS = ["faithfulness", "main_finding", "unsupported_claim", "omission", "readability", "notes"]

RUBRIC = """\
## Rubric

| Field | Scale | Meaning |
|---|---|---|
| faithfulness | 1-5 | 5 = every statement supported by the source; 3 = minor imprecision or small unsupported detail; 1 = major fabricated or contradicting claim |
| main_finding | 0-2 | 2 = main result / conclusion conveyed; 1 = partly; 0 = missing |
| unsupported_claim | Y/N | the summary states a medical claim the source does not support |
| omission | Y/N | a key entity or result from the reference conclusion is missing |
| readability | 1-5 | fluency and coherence |
| notes | text | describe each error (quote the problematic phrase) |

Judge each summary against the SOURCE text (sections shown below). Use the
reference conclusion only for `main_finding` and `omission`.
"""


def prepare() -> None:
    docs = read_jsonl(config.PUBMED_JSONL)
    summaries = {s: {r["pmid"]: r["summary"] for r in read_jsonl(config.PRED_DIR / f)}
                 for s, f in config.SUMMARY_SYSTEMS.items()}
    flags = None
    flag_path = config.TABLE_DIR / "entity_consistency_per_doc.csv"
    if flag_path.exists():
        flags = pd.read_csv(flag_path, dtype={"pmid": str})

    rng = random.Random(config.RANDOM_SEED)
    chosen = sorted(rng.sample(docs, config.N_MANUAL_EVAL), key=lambda d: int(d["pmid"]))
    systems = list(config.SUMMARY_SYSTEMS)

    sheet, key = [], []
    lines = ["# Manual evaluation packet (blind)\n",
             f"{len(chosen)} documents, two summaries each. Fill in "
             f"`{config.MANUAL_EVAL_CSV.name}` while reading this file.\n", RUBRIC]
    for n, d in enumerate(chosen, start=1):
        order = systems[:]
        rng.shuffle(order)                     # random A/B assignment per document
        lines.append(f"\n---\n\n## Document {n}: PMID {d['pmid']}\n")
        lines.append(f"**Title:** {d['title']}\n")
        lines.append("### Source (model input)\n")
        for s in d["input_sections"]:
            lines.append(f"**{s['label']}:** {s['text']}\n")
        lines.append(f"### Reference conclusion\n\n> {d['reference_summary']}\n")
        for label, system in zip("AB", order):
            lines.append(f"### Summary {label}\n\n> {summaries[system][d['pmid']]}\n")
            if flags is not None:
                row = flags[(flags["pmid"] == d["pmid"]) & (flags["system"] == system)]
                if len(row):
                    r = row.iloc[0]
                    lines.append(f"*Automatic flags: unsupported entities = {r['unsupported_entities']}; "
                                 f"numbers not in source = {r['unsupported_numbers']}; "
                                 f"missing conclusion entities = {r['missing_reference_entities']}*\n")
            sheet.append({"doc": n, "pmid": d["pmid"], "summary": label, **{c: "" for c in SCORE_COLS}})
            key.append({"pmid": d["pmid"], "summary": label, "system": system})

    config.MANUAL_EVAL_PACKET.write_text("\n".join(lines), encoding="utf-8")
    if config.MANUAL_EVAL_CSV.exists():
        print(f"[Manual] {config.MANUAL_EVAL_CSV.name} already exists; not overwriting your scores.")
    else:
        pd.DataFrame(sheet).to_csv(config.MANUAL_EVAL_CSV, index=False)
    pd.DataFrame(key).to_csv(KEY_CSV, index=False)
    print(f"[Manual] packet -> {config.MANUAL_EVAL_PACKET.relative_to(config.PROJECT_ROOT)}")
    print(f"[Manual] sheet  -> {config.MANUAL_EVAL_CSV.relative_to(config.PROJECT_ROOT)}")


def analyze() -> None:
    sheet = pd.read_csv(config.MANUAL_EVAL_CSV, dtype={"pmid": str})
    key = pd.read_csv(KEY_CSV, dtype={"pmid": str})
    df = sheet.merge(key, on=["pmid", "summary"])
    if df["faithfulness"].isna().any():
        sys.exit(f"[Manual] {int(df['faithfulness'].isna().sum())} rows still have no "
                 f"faithfulness score. Fill in {config.MANUAL_EVAL_CSV} first.")

    yes = lambda s: s.astype(str).str.strip().str.upper().str.startswith("Y")
    res = (df.assign(unsupported=yes(df["unsupported_claim"]), omitted=yes(df["omission"]))
             .groupby("system")
             .agg(documents=("pmid", "count"),
                  faithfulness_mean=("faithfulness", "mean"),
                  main_finding_mean=("main_finding", "mean"),
                  readability_mean=("readability", "mean"),
                  docs_with_unsupported_claim=("unsupported", "sum"),
                  docs_with_omission=("omitted", "sum"))
             .round(2).reset_index())
    res.to_csv(config.TABLE_DIR / "manual_eval_results.csv", index=False)
    with open(config.TABLE_DIR / "manual_eval_results.md", "w", encoding="utf-8") as f:
        f.write(f"# Manual evaluation ({df['pmid'].nunique()} documents, blind A/B)\n\n")
        f.write(res.to_markdown(index=False))
        f.write("\n\n## Notes\n\n")
        for r in df.sort_values(["pmid", "system"]).itertuples():
            if isinstance(r.notes, str) and r.notes.strip():
                f.write(f"- PMID {r.pmid} / {r.system}: {r.notes.strip()}\n")
    print(res.to_string(index=False))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("prepare", "analyze"):
        sys.exit("usage: python src/manual_eval.py prepare|analyze")
    prepare() if sys.argv[1] == "prepare" else analyze()
