"""
textrank_summarizer.py
----------------------
Step 6 of the pipeline (Dec 10): TextRank extractive summarization baseline.

Algorithm (Mihalcea & Tarau, 2004), implemented from scratch:
  1. Split the model input (all abstract sections EXCEPT the conclusion) into
     sentences.
  2. Represent each sentence as a TF-IDF vector (English stopwords removed,
     sublinear term frequency). The IDF is computed over the sentences of the
     same document, so very common words in that abstract are down-weighted.
  3. Build an undirected weighted graph: nodes = sentences, edge weight =
     cosine similarity between two sentences (weak edges below
     TEXTRANK_MIN_SIM are removed).
  4. Run weighted PageRank on the graph; a sentence is important if it is
     similar to many other important sentences.
  5. Pick sentences in descending score order until TEXTRANK_WORD_BUDGET words
     are selected, then output them in their ORIGINAL order for readability.

Output
  results/predictions/summaries_textrank.jsonl

Usage:
    python src/textrank_summarizer.py
"""

import re
from typing import List

import networkx as nx
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import config
from utils import read_jsonl, write_jsonl

MIN_SENT_WORDS = 6  # very short fragments (e.g. "Results:") are never selected


def split_sentences(text: str) -> List[str]:
    """Sentence-split with NLTK Punkt; fall back to a regex if Punkt is missing."""
    try:
        from nltk.tokenize import sent_tokenize
        sents = sent_tokenize(text)
    except LookupError:
        # Split after . ! ? followed by whitespace and an upper-case letter/digit
        sents = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(])", text)
    return [s.strip() for s in sents if s.strip()]


def textrank_scores(sentences: List[str]) -> np.ndarray:
    """Return one PageRank score per sentence."""
    if len(sentences) == 1:
        return np.array([1.0])
    tfidf = TfidfVectorizer(stop_words="english", sublinear_tf=True, lowercase=True)
    try:
        X = tfidf.fit_transform(sentences)
    except ValueError:  # every sentence consisted only of stopwords
        return np.ones(len(sentences)) / len(sentences)

    sim = cosine_similarity(X)
    np.fill_diagonal(sim, 0.0)            # no self-loops
    sim[sim < config.TEXTRANK_MIN_SIM] = 0.0

    graph = nx.from_numpy_array(sim)
    if graph.number_of_edges() == 0:
        return np.ones(len(sentences)) / len(sentences)
    pr = nx.pagerank(graph, alpha=config.TEXTRANK_DAMPING, weight="weight", max_iter=200)
    return np.array([pr[i] for i in range(len(sentences))])


def summarize(text: str, word_budget: int = config.TEXTRANK_WORD_BUDGET) -> dict:
    sentences = split_sentences(text)
    scores = textrank_scores(sentences)

    # Rank sentences; ties are broken by earlier position (stable sort on -score)
    order = sorted(range(len(sentences)), key=lambda i: (-scores[i], i))
    chosen, n_words = [], 0
    for i in order:
        w = len(sentences[i].split())
        if w < MIN_SENT_WORDS:
            continue
        chosen.append(i)
        n_words += w
        if n_words >= word_budget:
            break
    chosen.sort()  # restore original order
    summary = " ".join(sentences[i] for i in chosen)
    return {"summary": summary, "selected_sentences": chosen,
            "n_source_sentences": len(sentences),
            "scores": [round(float(s), 5) for s in scores],
            "n_words": len(summary.split())}


def main() -> None:
    docs = read_jsonl(config.PUBMED_JSONL)
    out_records = []
    for d in docs:
        res = summarize(d["input_text"])
        out_records.append({"pmid": d["pmid"], **res})
    out = config.PRED_DIR / config.SUMMARY_SYSTEMS["TextRank"]
    write_jsonl(out_records, out)
    avg = np.mean([r["n_words"] for r in out_records])
    print(f"[TextRank] {len(out_records)} summaries (avg {avg:.1f} words) -> "
          f"{out.relative_to(config.PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
