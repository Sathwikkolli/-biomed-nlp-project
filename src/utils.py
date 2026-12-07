"""
utils.py
--------
Small helper functions shared by several scripts (JSONL I/O, tokenisation).
"""

import json
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# A simple, deterministic tokenizer: words (letters/digits/underscore) or single
# punctuation characters. Used by the dictionary baseline so that dictionary
# entries and documents are split in exactly the same way.
TOKEN_RE = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def tokenize_with_offsets(text: str) -> List[Tuple[str, int, int]]:
    """Return a list of (token, start_char, end_char) for `text`."""
    return [(m.group(), m.start(), m.end()) for m in TOKEN_RE.finditer(text)]


def normalize_token(tok: str) -> str:
    """Lower-case normalisation applied to tokens before dictionary lookup."""
    return tok.lower()


def write_jsonl(records: Iterable[dict], path: Path) -> int:
    """Write an iterable of dicts as JSON Lines. Returns number of records."""
    n = 0
    with open(path, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n += 1
    return n


def read_jsonl(path: Path) -> List[dict]:
    """Read a JSON Lines file into a list of dicts."""
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
