"""
preprocess.py
-------------
Step 2 of the pipeline (Dec 8): turn the raw downloads into clean, sampled
JSONL files that every later experiment reads.

BC5CDR
  * Parse the PubTator files (title line, abstract line, one line per mention).
  * Document text = title + " " + abstract  (this is how PubTator offsets work).
  * Validate every annotation: text[start:end] must equal the annotated mention.
    Mismatches are dropped and counted.
  * Normalise labels to upper case (CHEMICAL / DISEASE); de-duplicate spans.
  * Training + Development splits -> source for the dictionary baseline.
  * A seeded random sample of N_NER_DOCS Test abstracts -> evaluation set.
  * NOTE: document text is NOT lower-cased or otherwise altered, because the
    gold entity offsets refer to the original characters. Case-folding is done
    inside the dictionary matcher instead.

PubMed
  * Parse efetch XML; keep abstracts with >= 3 labelled sections and a
    CONCLUSION(S) section.
  * Model input  = every section before the conclusion (conclusion excluded,
    as required by the assignment). Sections after it (e.g. trial
    registration) are also excluded.
  * Reference    = the conclusion section text.
  * Clean text: Unicode NFKC normalisation and whitespace collapsing.
  * Filter by input length, then sample N_SUMM_DOCS documents with a fixed seed.

Usage:
    python src/preprocess.py
"""

import json
import random
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import config
from utils import write_jsonl


# ===========================================================================
# BC5CDR
# ===========================================================================
def find_split_file(keyword: str) -> Path:
    """Locate the PubTator file for a split (Training / Development / Test)."""
    candidates = [
        p for p in config.BC5CDR_EXTRACT_DIR.rglob("*PubTator*.txt")
        if keyword.lower() in p.name.lower() and "__MACOSX" not in p.parts
    ]
    if not candidates:
        sys.exit(f"Could not find the BC5CDR {keyword} PubTator file. "
                 f"Run `python src/download_data.py --only bc5cdr` first.")
    return sorted(candidates)[0]


def parse_pubtator(path: Path):
    """Parse a PubTator file into a list of document dicts.

    Returns (docs, n_offset_mismatches).
    """
    docs, current = [], None
    n_mismatch = 0

    def finish(doc):
        # Build the full text and validate/clean the annotations.
        nonlocal n_mismatch
        text = doc["title"] + " " + doc["abstract"]
        seen, ents = set(), []
        for e in doc.pop("_raw_ents"):
            if text[e["start"]:e["end"]] != e["text"]:
                n_mismatch += 1
                continue
            key = (e["start"], e["end"], e["type"])
            if key in seen:
                continue
            seen.add(key)
            ents.append(e)
        doc["text"] = text
        doc["entities"] = sorted(ents, key=lambda x: (x["start"], x["end"]))
        docs.append(doc)

    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                # Blank line = end of document
                if current:
                    finish(current)
                    current = None
                continue

            # Title / abstract lines look like:  PMID|t|text   or   PMID|a|text
            parts = line.split("|", 2)
            if len(parts) == 3 and parts[1] in ("t", "a") and parts[0].isdigit():
                pmid, kind, content = parts
                if current is None:
                    current = {"pmid": pmid, "title": "", "abstract": "", "_raw_ents": []}
                if kind == "t":
                    current["title"] = content
                else:
                    current["abstract"] = content
                continue

            # Annotation lines are tab-separated:
            #   PMID  start  end  mention  type  MeSH-ID  [extra columns]
            # Relation lines are:  PMID  CID  chemical-ID  disease-ID  (skipped)
            cols = line.split("\t")
            if len(cols) >= 6 and cols[1].isdigit():
                current["_raw_ents"].append({
                    "start": int(cols[1]),
                    "end": int(cols[2]),
                    "text": cols[3],
                    "type": cols[4].upper(),
                    "mesh_id": cols[5],
                })
    if current:
        finish(current)
    return docs, n_mismatch


def entity_stats(docs) -> dict:
    """Corpus statistics used in the dataset section of the report."""
    type_counts = Counter(e["type"] for d in docs for e in d["entities"])
    n_words = [len(d["text"].split()) for d in docs]
    return {
        "documents": len(docs),
        "entities_total": sum(type_counts.values()),
        "entities_by_type": dict(type_counts),
        "unique_mentions": len({(e["text"].lower(), e["type"]) for d in docs for e in d["entities"]}),
        "avg_words_per_doc": round(sum(n_words) / max(len(n_words), 1), 1),
    }


def preprocess_bc5cdr() -> dict:
    split_docs, mismatches = {}, {}
    for split in ("Training", "Development", "Test"):
        path = find_split_file(split)
        split_docs[split], mismatches[split] = parse_pubtator(path)
        print(f"[BC5CDR] {split:<12} {len(split_docs[split]):>4} docs  "
              f"({mismatches[split]} annotations dropped: offset mismatch)  <- {path.name}")

    # Dictionary source: training + development splits
    train_dev = split_docs["Training"] + split_docs["Development"]
    write_jsonl(train_dev, config.BC5CDR_TRAIN_JSONL)

    # Evaluation sample: seeded random subset of the TEST split
    rng = random.Random(config.RANDOM_SEED)
    sample = rng.sample(split_docs["Test"], config.N_NER_DOCS)
    sample.sort(key=lambda d: int(d["pmid"]))
    write_jsonl(sample, config.BC5CDR_EVAL_JSONL)

    stats = {
        "train_dev": entity_stats(train_dev),
        "test_sample": entity_stats(sample),
        "test_sample_pmids": [d["pmid"] for d in sample],
        "dropped_offset_mismatches": mismatches,
    }
    print(f"[BC5CDR] Train+Dev: {stats['train_dev']}")
    print(f"[BC5CDR] Test sample: {stats['test_sample']}")
    return stats


# ===========================================================================
# PubMed
# ===========================================================================
def clean_text(s: str) -> str:
    """Unicode-normalise and collapse whitespace."""
    s = unicodedata.normalize("NFKC", s)
    return re.sub(r"\s+", " ", s).strip()


def is_conclusion(label: str, category: str) -> bool:
    return category.upper() == "CONCLUSIONS" or "CONCLUSION" in label.upper()


def parse_pubmed_xml(path: Path):
    """Yield one dict per article that has a labelled (structured) abstract."""
    root = ET.parse(path).getroot()
    for art in root.iter("PubmedArticle"):
        pmid = art.findtext("MedlineCitation/PMID")
        title_el = art.find("MedlineCitation/Article/ArticleTitle")
        title = clean_text("".join(title_el.itertext())) if title_el is not None else ""
        sections = []
        for at in art.findall("MedlineCitation/Article/Abstract/AbstractText"):
            # itertext() keeps text inside inline tags such as <i>, <sup>
            sections.append({
                "label": at.get("Label", "") or "",
                "category": at.get("NlmCategory", "") or "",
                "text": clean_text("".join(at.itertext())),
            })
        yield {"pmid": pmid, "title": title, "sections": sections}


def build_summarization_record(art: dict):
    """Split a structured abstract into (input, reference). Returns None if unusable."""
    secs = [s for s in art["sections"] if s["text"]]
    if len(secs) < 3 or not all(s["label"] for s in secs):
        return None  # not a structured abstract
    concl_idx = [i for i, s in enumerate(secs) if is_conclusion(s["label"], s["category"])]
    if not concl_idx:
        return None
    ci = concl_idx[0]
    if ci < 2:
        return None  # conclusion must follow at least two content sections

    input_sections = secs[:ci]            # everything BEFORE the conclusion
    reference = secs[ci]["text"]          # the conclusion = reference summary
    input_text = " ".join(s["text"] for s in input_sections)

    n_in, n_ref = len(input_text.split()), len(reference.split())
    if not (config.PUBMED_MIN_WORDS <= n_in <= config.PUBMED_MAX_WORDS) or n_ref < 15:
        return None

    return {
        "pmid": art["pmid"],
        "title": art["title"],
        "input_sections": input_sections,
        "input_text": input_text,
        "reference_summary": reference,
        "excluded_sections": [s["label"] for s in secs[ci:]],
        "n_input_words": n_in,
        "n_reference_words": n_ref,
    }


def preprocess_pubmed() -> dict:
    xml_files = sorted(config.PUBMED_RAW_DIR.glob("*.xml"))
    if not xml_files:
        sys.exit("No PubMed XML found. Run `python src/download_data.py --only pubmed` first.")

    candidates, n_articles = [], 0
    for path in xml_files:
        for art in parse_pubmed_xml(path):
            n_articles += 1
            rec = build_summarization_record(art)
            if rec:
                candidates.append(rec)
    candidates.sort(key=lambda r: int(r["pmid"]))
    print(f"[PubMed] {n_articles} articles parsed, {len(candidates)} usable structured abstracts")

    if len(candidates) < config.N_SUMM_DOCS:
        print(f"[PubMed] WARNING: only {len(candidates)} usable abstracts "
              f"(wanted {config.N_SUMM_DOCS}); using all of them.")
        sample = candidates
    else:
        rng = random.Random(config.RANDOM_SEED)
        sample = sorted(rng.sample(candidates, config.N_SUMM_DOCS), key=lambda r: int(r["pmid"]))

    write_jsonl(sample, config.PUBMED_JSONL)
    # Save the chosen PMIDs so download_data.py can re-fetch exactly this sample.
    config.PUBMED_PMIDS_TXT.write_text("\n".join(r["pmid"] for r in sample) + "\n")

    stats = {
        "articles_parsed": n_articles,
        "usable_structured": len(candidates),
        "sampled": len(sample),
        "avg_input_words": round(sum(r["n_input_words"] for r in sample) / max(len(sample), 1), 1),
        "avg_reference_words": round(sum(r["n_reference_words"] for r in sample) / max(len(sample), 1), 1),
        "query": config.PUBMED_QUERY,
    }
    print(f"[PubMed] {stats}")
    return stats


def main() -> None:
    stats = {"bc5cdr": preprocess_bc5cdr(), "pubmed": preprocess_pubmed()}
    out = config.PROCESSED_DIR / "dataset_stats.json"
    out.write_text(json.dumps(stats, indent=2))
    print(f"Dataset statistics -> {out.relative_to(config.PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
