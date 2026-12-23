"""Fetch fixed, public historical editions verbatim for local research."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "tmp/interior_custody"
SOURCES = PRIVATE / "sources"
SYR = "https://raw.githubusercontent.com/ETCBC/syrnt/dae3eb6ff62b9b272fb503646796c25d248175ce/"
QAC = "https://raw.githubusercontent.com/cltk/arabic_morphology_quranic-corpus/b5abd4d8fadd775f3329f34cbe10531fac71e391/quranic-corpus-morphology-0.4.txt"


def main():
    files = {"qac.txt": QAC, "syrnt_license.txt": SYR + "LICENSE",
             "syrnt_about.md": SYR + "docs/about.md", "syrnt_docs.md": SYR + "docs/transcription.md"}
    for feature in ["word", "root", "stem", "chapter", "book", "otype", "oslots", "otext"]:
        files[feature + ".tf"] = SYR + "tf/0.1/" + feature + ".tf"
    SOURCES.mkdir(parents=True, exist_ok=True)
    receipts = []
    for name, url in files.items():
        path = SOURCES / name
        if not path.exists():
            with urlopen(url, timeout=45) as res:
                raw = res.read()
            path.write_bytes(raw)
        raw = path.read_bytes()
        receipts.append({"name": name, "url": url, "sha256": hashlib.sha256(raw).hexdigest(),
                         "bytes": len(raw), "date": "2026-12-02"})
    (PRIVATE / "source_receipt.json").write_text(json.dumps(receipts, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
