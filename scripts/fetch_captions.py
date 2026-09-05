"""Re-extract figure captions and paper metadata from Europe PMC.

The first harvest truncated captions at 400 characters and let some PMC status
boilerplate leak in. This script fetches the full-text XML again and stores clean
records in metadata/figures.json and metadata/papers.json.

Network is used only here. Everything downstream reads the JSON files.

    python scripts/fetch_captions.py            # only papers not already cached
    python scripts/fetch_captions.py --refresh  # re-fetch everything
"""

import argparse
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent))
from paths import METADATA, RAW, ensure_dirs  # noqa: E402

FIGURES_JSON = METADATA / "figures.json"
PAPERS_JSON = METADATA / "papers.json"

EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest"
TIMEOUT = 60

# PMC full-text XML sometimes carries a block of processing flags. Drop it.
JUNK = re.compile(r"pmc-(status|prop)-[\w-]+\s+\w+", re.I)


def strip_tags(xml_fragment: str) -> str:
    """Turn an XML fragment into plain readable text."""
    text = re.sub(r"<[^>]+>", " ", xml_fragment)
    text = text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    text = text.replace("&#x000a0;", " ").replace("&quot;", '"')
    text = JUNK.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_figures(pmcid: str, xml: str) -> list[dict]:
    """Pull one record per <fig> element: label, caption, referenced image files."""
    records = []
    for block in re.findall(r"<fig\b.*?</fig>", xml, re.S):
        label_match = re.search(r"<label>(.*?)</label>", block, re.S)
        caption_match = re.search(r"<caption>(.*?)</caption>", block, re.S)
        files = [
            f
            for f in re.findall(r'xlink:href="([^"]+)"', block)
            # graphic hrefs have no extension; skip accession numbers like NM_001386393.1
            if not re.match(r"^[A-Z]{2}_\d+(\.\d+)?$", f)
        ]
        records.append(
            {
                "pmcid": pmcid,
                "fig_label": strip_tags(label_match.group(1)) if label_match else "",
                "caption": strip_tags(caption_match.group(1)) if caption_match else "",
                "files": files,
            }
        )
    return records


def fetch(pmcid: str) -> tuple[str, list[dict]]:
    try:
        with urllib.request.urlopen(f"{EPMC}/{pmcid}/fullTextXML", timeout=TIMEOUT) as r:
            xml = r.read().decode("utf8", "replace")
        return pmcid, parse_figures(pmcid, xml)
    except Exception as exc:  # network hiccup, paywalled, withdrawn
        print(f"  ! {pmcid}: {type(exc).__name__}")
        return pmcid, []


def load_papers() -> dict[str, dict]:
    """Paper-level metadata captured by the original harvest (licence, year, journal)."""
    raw = json.loads((METADATA / "pmcids.json").read_text(encoding="utf8"))
    return {
        pmcid: {
            "pmcid": pmcid,
            "licence": licence or "UNKNOWN",
            "year": year or "UNKNOWN",
            "journal": journal or "UNKNOWN",
            "title": title or "UNKNOWN",
        }
        for pmcid, licence, year, journal, title in raw
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--refresh", action="store_true", help="re-fetch even if cached")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    ensure_dirs()
    papers = load_papers()
    PAPERS_JSON.write_text(json.dumps(papers, indent=1, ensure_ascii=False), encoding="utf8")
    print(f"papers        : {len(papers)} -> {PAPERS_JSON.name}")

    # only bother with papers whose images we actually downloaded
    have_images = {d.name for d in RAW.iterdir() if d.is_dir()}
    todo = sorted(have_images & set(papers))

    cached: dict[str, list[dict]] = {}
    if FIGURES_JSON.exists() and not args.refresh:
        for rec in json.loads(FIGURES_JSON.read_text(encoding="utf8")):
            cached.setdefault(rec["pmcid"], []).append(rec)
        todo = [p for p in todo if p not in cached]

    if todo:
        print(f"fetching      : {len(todo)} papers ({args.workers} workers)")
        with ThreadPoolExecutor(args.workers) as pool:
            for pmcid, figs in pool.map(fetch, todo):
                cached[pmcid] = figs
    else:
        print("fetching      : nothing new (use --refresh to force)")

    all_figs = [f for figs in cached.values() for f in figs]
    FIGURES_JSON.write_text(json.dumps(all_figs, indent=1, ensure_ascii=False), encoding="utf8")

    with_caption = sum(1 for f in all_figs if f["caption"])
    print(f"figures       : {len(all_figs)} -> {FIGURES_JSON.name}")
    print(f"with caption  : {with_caption} ({100 * with_caption / max(1, len(all_figs)):.0f}%)")


if __name__ == "__main__":
    main()
