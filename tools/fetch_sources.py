"""Fetch original sources with checksums; never silently replace cached data."""
from __future__ import annotations
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "ZL": ("https://voynich.nu/data/ZL3b-n.txt", "data/raw/transcriptions/ZL3b-n.txt"),
    "IT": ("https://voynich.nu/data/IT2a-n.txt", "data/raw/transcriptions/IT2a-n.txt"),
    "CD": ("https://voynich.nu/data/CD2a-n.txt", "data/raw/transcriptions/CD2a-n.txt"),
    "FG": ("https://voynich.nu/data/FG2a-n.txt", "data/raw/transcriptions/FG2a-n.txt"),
    "GC": ("https://voynich.nu/data/GC2a-n.txt", "data/raw/transcriptions/GC2a-n.txt"),
    "IVTFF": ("https://voynich.nu/software/ivtt/IVTFF_format.pdf", "data/raw/documentation/IVTFF_format.pdf"),
    "YALE": ("https://collections.library.yale.edu/manifests/2002046", "data/raw/metadata/yale_2002046_manifest.json"),
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", nargs="+", choices=SOURCES, default=list(SOURCES))
    args = parser.parse_args()
    manifest_path = ROOT / "data/metadata/download_manifest.json"
    manifest = json.loads(manifest_path.read_text("utf-8")) if manifest_path.exists() else {}
    for source_id in args.sources:
        url, local_path = SOURCES[source_id]
        target = ROOT / local_path
        if target.exists():
            digest = hashlib.sha256(target.read_bytes()).hexdigest()
            if source_id not in manifest or manifest[source_id]["sha256"] != digest:
                raise RuntimeError(f"Untracked or modified raw file: {target}")
            print(f"{source_id}: cached and verified ({target.stat().st_size} bytes)", flush=True)
            continue
        request = Request(url, headers={"User-Agent": "VoynichAI-local-research/0.1"})
        with urlopen(request, timeout=45) as response:
            blob = response.read(10_000_001)
            if len(blob) > 10_000_000:
                raise RuntimeError("Unexpectedly large response")
            metadata = {"id": source_id, "url": url, "resolved_url": response.url,
                        "retrieved_at": datetime.now(timezone.utc).isoformat(),
                        "local_path": local_path, "bytes": len(blob),
                        "sha256": hashlib.sha256(blob).hexdigest(),
                        "content_type": response.headers.get("Content-Type"),
                        "last_modified": response.headers.get("Last-Modified"),
                        "license": ("CC0 per maintainer" if source_id in {"ZL", "IT", "CD", "FG", "GC"} else "Source-specific terms; see source_inventory.json"),
                        "license_source": ("https://voynich.nu/roadmap.html" if source_id in {"ZL", "IT", "CD", "FG", "GC"} else None)}
        if source_id not in {"IVTFF", "YALE"} and not blob.startswith(b"#=IVTFF"):
            raise RuntimeError(f"Invalid IVTFF response for {source_id}")
        if source_id == "IVTFF" and not blob.startswith(b"%PDF"):
            raise RuntimeError("Invalid PDF response")
        if source_id == "YALE":
            json.loads(blob)
        if source_id in manifest and metadata['sha256'] != manifest[source_id]['sha256']:
            raise RuntimeError(f'Upstream bytes changed for pinned source {source_id}; create a new source version explicitly')
        if source_id in manifest:
            metadata = manifest[source_id]  # Exact restoration preserves original acquisition provenance.
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(blob)
        manifest[source_id] = metadata
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"{source_id}: downloaded {len(blob)} bytes; sha256={metadata['sha256']}", flush=True)

if __name__ == "__main__":
    main()
