"""
download_data.py
----------------
Step 1 of the pipeline (Dec 7): obtain both datasets.

1. BC5CDR (BioCreative V Chemical-Disease Relation corpus)
   - 1,500 PubMed abstracts (500 train / 500 dev / 500 test) annotated with
     Chemical and Disease mentions, distributed in PubTator format.
   - Used for the entity extraction experiments.

2. Structured PubMed abstracts
   - Retrieved with the NCBI E-utilities API (esearch + efetch).
   - Randomized controlled trials with labelled sections
     (BACKGROUND / METHODS / RESULTS / CONCLUSIONS).
   - Used for the summarization experiments (CONCLUSIONS = reference summary).

Usage:
    python src/download_data.py            # download both
    python src/download_data.py --only bc5cdr
    python src/download_data.py --only pubmed
"""

import argparse
import sys
import time
import zipfile
from pathlib import Path

import requests

import config

# NCBI asks automated clients to identify the tool. No personal data is sent.
NCBI_TOOL = "biomed_nlp_course_project"
HEADERS = {"User-Agent": "biomed-nlp-course-project/1.0"}


# ---------------------------------------------------------------------------
# BC5CDR
# ---------------------------------------------------------------------------
def download_bc5cdr() -> None:
    """Download and extract the BC5CDR corpus (skips if already present)."""
    if not config.BC5CDR_ZIP.exists():
        last_err = None
        for url in config.BC5CDR_URLS:
            try:
                print(f"[BC5CDR] Downloading from {url}")
                r = requests.get(url, headers=HEADERS, timeout=120)
                r.raise_for_status()
                # A valid zip starts with the bytes "PK"; guards against HTML error pages.
                if not r.content.startswith(b"PK"):
                    raise ValueError("response is not a zip file")
                config.BC5CDR_ZIP.write_bytes(r.content)
                print(f"[BC5CDR] Saved {len(r.content) / 1e6:.1f} MB -> {config.BC5CDR_ZIP}")
                break
            except Exception as e:  # try the next mirror
                last_err = e
                print(f"[BC5CDR]   failed: {e}")
        else:
            sys.exit(
                f"[BC5CDR] All mirrors failed ({last_err}). Download CDR_Data.zip "
                f"manually and place it at {config.BC5CDR_ZIP}"
            )

    # Extract the archive
    with zipfile.ZipFile(config.BC5CDR_ZIP) as zf:
        zf.extractall(config.BC5CDR_EXTRACT_DIR)

    # Report which PubTator files were found (layout differs between mirrors,
    # so preprocessing searches for them recursively).
    found = sorted(config.BC5CDR_EXTRACT_DIR.rglob("*PubTator*.txt"))
    print("[BC5CDR] PubTator files found:")
    for p in found:
        print("   ", p.relative_to(config.PROJECT_ROOT))
    if not found:
        sys.exit("[BC5CDR] No PubTator files found inside the zip.")


# ---------------------------------------------------------------------------
# PubMed structured abstracts
# ---------------------------------------------------------------------------
def esearch(query: str, retmax: int) -> list:
    """Return a list of PMIDs matching `query` (sorted by relevance)."""
    params = {
        "db": "pubmed",
        "term": query,
        "retmax": retmax,
        "retmode": "json",
        "tool": NCBI_TOOL,
    }
    r = requests.get(f"{config.EUTILS_BASE}/esearch.fcgi", params=params,
                     headers=HEADERS, timeout=60)
    r.raise_for_status()
    return r.json()["esearchresult"]["idlist"]


def efetch_xml(pmids: list, batch_size: int = 200) -> list:
    """Fetch PubMed XML records for `pmids` in batches; returns saved file paths."""
    paths = []
    for i in range(0, len(pmids), batch_size):
        batch = pmids[i:i + batch_size]
        data = {
            "db": "pubmed",
            "id": ",".join(batch),
            "retmode": "xml",
            "rettype": "abstract",
            "tool": NCBI_TOOL,
        }
        # POST is used because a long list of IDs can exceed URL length limits.
        r = requests.post(f"{config.EUTILS_BASE}/efetch.fcgi", data=data,
                          headers=HEADERS, timeout=120)
        r.raise_for_status()
        out = config.PUBMED_RAW_DIR / f"pubmed_batch_{i // batch_size:02d}.xml"
        out.write_bytes(r.content)
        paths.append(out)
        print(f"[PubMed] Saved {len(batch)} records -> {out.name}")
        time.sleep(0.5)  # stay well under NCBI's 3 requests/second limit
    return paths


def download_pubmed() -> None:
    """Download candidate structured abstracts from PubMed.

    If data/pubmed_pmids.txt already exists (created by preprocess.py after the
    first run), exactly those PMIDs are re-fetched so the sample is identical
    every time. Otherwise a fresh search is run and preprocessing selects the
    final sample.
    """
    for old in config.PUBMED_RAW_DIR.glob("*.xml"):
        old.unlink()

    if config.PUBMED_PMIDS_TXT.exists():
        pmids = config.PUBMED_PMIDS_TXT.read_text().split()
        print(f"[PubMed] Re-fetching the {len(pmids)} PMIDs listed in "
              f"{config.PUBMED_PMIDS_TXT.name} (reproducible sample)")
    else:
        print(f"[PubMed] Searching: {config.PUBMED_QUERY}")
        pmids = esearch(config.PUBMED_QUERY, config.PUBMED_SEARCH_MAX)
        print(f"[PubMed] {len(pmids)} candidate PMIDs")
    efetch_xml(pmids)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", choices=["bc5cdr", "pubmed"], default=None)
    args = ap.parse_args()

    if args.only in (None, "bc5cdr"):
        download_bc5cdr()
    if args.only in (None, "pubmed"):
        download_pubmed()


if __name__ == "__main__":
    main()
