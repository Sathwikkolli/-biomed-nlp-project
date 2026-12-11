"""
abstractive_summarizer.py
-------------------------
Step 7 of the pipeline (Dec 10): pretrained abstractive summarization.

Model: sshleifer/distilbart-cnn-12-6 (DistilBART: a distilled BART-large with
12 encoder / 6 decoder layers, fine-tuned on CNN/DailyMail news). It is used
as-is, without biomedical fine-tuning, as allowed by the assignment. Because
it was trained on news, its behaviour on clinical abstracts is itself part of
what we analyse (domain shift, unsupported claims).

Input: all abstract sections EXCEPT the conclusion (the conclusion is the
reference summary). Inputs are ~150-450 words, well within BART's 1,024-token
limit, so no truncation happens in practice (we still truncate defensively).

Decoding: beam search (4 beams), 30-96 output tokens, no repeated trigrams.

Output
  results/predictions/summaries_distilbart.jsonl

Usage:
    python src/abstractive_summarizer.py                  # summarise
    python src/abstractive_summarizer.py --download-only  # cache the model (login node)
"""

import argparse
import time

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

import config
from utils import read_jsonl, write_jsonl


def load(model_name: str):
    tok = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
    return tok, model


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--download-only", action="store_true",
                    help="only download the model into the Hugging Face cache")
    args = ap.parse_args()

    tok, model = load(config.ABSTRACTIVE_MODEL)
    if args.download_only:
        print(f"[DistilBART] {config.ABSTRACTIVE_MODEL} cached.")
        return

    torch.manual_seed(config.RANDOM_SEED)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device).eval()
    print(f"[DistilBART] {config.ABSTRACTIVE_MODEL} on {device}")

    docs = read_jsonl(config.PUBMED_JSONL)
    records, t0 = [], time.time()
    for i in range(0, len(docs), config.ABS_BATCH_SIZE):
        batch = docs[i:i + config.ABS_BATCH_SIZE]
        enc = tok([d["input_text"] for d in batch], return_tensors="pt",
                  padding=True, truncation=True, max_length=1024).to(device)
        n_truncated = sum(int(m.sum()) >= 1024 for m in enc["attention_mask"])
        with torch.no_grad():
            out = model.generate(
                **enc,
                num_beams=config.ABS_NUM_BEAMS,
                min_length=config.ABS_MIN_TOKENS,
                max_length=config.ABS_MAX_TOKENS,
                no_repeat_ngram_size=3,
                length_penalty=1.0,
                early_stopping=True,
            )
        texts = tok.batch_decode(out, skip_special_tokens=True)
        for d, s in zip(batch, texts):
            s = " ".join(s.split())  # tidy whitespace
            records.append({"pmid": d["pmid"], "summary": s, "n_words": len(s.split())})
        if n_truncated:
            print(f"[DistilBART]   warning: {n_truncated} input(s) truncated at 1024 tokens")
        print(f"[DistilBART]   {len(records)}/{len(docs)} done")

    out_path = config.PRED_DIR / config.SUMMARY_SYSTEMS["DistilBART"]
    write_jsonl(records, out_path)
    avg = sum(r["n_words"] for r in records) / len(records)
    print(f"[DistilBART] {len(records)} summaries (avg {avg:.1f} words) in "
          f"{time.time() - t0:.0f}s -> {out_path.relative_to(config.PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
