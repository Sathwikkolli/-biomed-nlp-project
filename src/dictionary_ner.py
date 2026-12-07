"""
dictionary_ner.py
-----------------
Step 3 of the pipeline (Dec 8): dictionary-based baseline for extracting
CHEMICAL and DISEASE entities.

Method
  1. Build a lexicon from the gold mentions in the BC5CDR Training and
     Development splits (never the Test split, so there is no leakage).
     - Each mention is tokenised and lower-cased -> lookup key.
     - Each key gets the type it was most often annotated with.
     - Noise filters: drop entries shorter than DICT_MIN_CHARS characters,
       purely numeric entries, common English stopwords, and entries whose
       majority type covers less than DICT_MIN_TYPE_RATIO of occurrences.
  2. Match the lexicon against each test document with greedy
     LONGEST-MATCH-FIRST scanning over tokens, so "breast cancer" is preferred
     over "cancer". Matching is case-insensitive and respects token boundaries
     (e.g. "pain" will not match inside "painful").

Output
  data/processed/medical_dictionary.tsv          the lexicon
  results/predictions/dictionary.jsonl          one line per document

Usage:
    python src/dictionary_ner.py
"""

import csv
from collections import Counter, defaultdict
from typing import Dict, List, Tuple

import config
from utils import normalize_token, read_jsonl, tokenize_with_offsets, write_jsonl

# A small stopword list so the baseline does not depend on downloaded resources.
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in", "is",
    "it", "of", "on", "or", "that", "the", "to", "was", "were", "with", "this",
    "these", "those", "which", "not", "no", "can", "may", "has", "have", "had",
}

Key = Tuple[str, ...]


# ---------------------------------------------------------------------------
# Lexicon construction
# ---------------------------------------------------------------------------
def mention_key(mention: str) -> Key:
    """Tokenise + lower-case a mention so lookup ignores case and spacing."""
    return tuple(normalize_token(t) for t, _, _ in tokenize_with_offsets(mention))


def build_dictionary(train_docs: List[dict]) -> Dict[Key, dict]:
    """Return {token-tuple: {"type", "count", "ratio", "surface"}}."""
    type_counts: Dict[Key, Counter] = defaultdict(Counter)
    surface: Dict[Key, str] = {}
    for doc in train_docs:
        for ent in doc["entities"]:
            key = mention_key(ent["text"])
            if key:
                type_counts[key][ent["type"]] += 1
                surface.setdefault(key, ent["text"])

    lexicon, dropped = {}, Counter()
    for key, counts in type_counts.items():
        joined = " ".join(key)
        best_type, best_n = counts.most_common(1)[0]
        total = sum(counts.values())
        ratio = best_n / total
        if len(joined.replace(" ", "")) < config.DICT_MIN_CHARS:
            dropped["too_short"] += 1
        elif joined.replace(" ", "").isdigit():
            dropped["numeric"] += 1
        elif joined in STOPWORDS:
            dropped["stopword"] += 1
        elif ratio < config.DICT_MIN_TYPE_RATIO:
            dropped["ambiguous_type"] += 1
        else:
            lexicon[key] = {"type": best_type, "count": total,
                            "ratio": round(ratio, 3), "surface": surface[key]}

    print(f"[Dictionary] {len(type_counts)} unique mentions -> {len(lexicon)} entries kept; "
          f"dropped: {dict(dropped)}")
    print(f"[Dictionary] entries by type: "
          f"{dict(Counter(v['type'] for v in lexicon.values()))}")
    return lexicon


def save_dictionary(lexicon: Dict[Key, dict]) -> None:
    with open(config.DICTIONARY_TSV, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["entry", "type", "train_count", "type_ratio", "example_surface"])
        for key, v in sorted(lexicon.items(), key=lambda kv: (-kv[1]["count"], kv[0])):
            w.writerow([" ".join(key), v["type"], v["count"], v["ratio"], v["surface"]])


# ---------------------------------------------------------------------------
# Matching
# ---------------------------------------------------------------------------
class DictionaryNER:
    """Greedy longest-match dictionary tagger."""

    def __init__(self, lexicon: Dict[Key, dict]):
        self.lexicon = lexicon
        # Only try n-gram lengths that actually occur in the lexicon (speed-up).
        self.lengths = sorted({len(k) for k in lexicon}, reverse=True)

    def __call__(self, text: str) -> List[dict]:
        tokens = tokenize_with_offsets(text)
        norm = [normalize_token(t) for t, _, _ in tokens]
        entities, i = [], 0
        while i < len(tokens):
            match_len = 0
            for n in self.lengths:              # longest candidate first
                if i + n > len(tokens):
                    continue
                entry = self.lexicon.get(tuple(norm[i:i + n]))
                if entry:
                    start, end = tokens[i][1], tokens[i + n - 1][2]
                    entities.append({"start": start, "end": end,
                                     "text": text[start:end], "type": entry["type"]})
                    match_len = n
                    break
            i += match_len if match_len else 1  # skip past a match, else advance one token
        return entities


def main() -> None:
    train_docs = read_jsonl(config.BC5CDR_TRAIN_JSONL)
    eval_docs = read_jsonl(config.BC5CDR_EVAL_JSONL)

    lexicon = build_dictionary(train_docs)
    save_dictionary(lexicon)

    tagger = DictionaryNER(lexicon)
    preds = [{"pmid": d["pmid"], "entities": tagger(d["text"])} for d in eval_docs]
    out = config.PRED_DIR / "dictionary.jsonl"
    write_jsonl(preds, out)
    n = sum(len(p["entities"]) for p in preds)
    print(f"[Dictionary] {n} entities predicted on {len(preds)} test docs -> "
          f"{out.relative_to(config.PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
