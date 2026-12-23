"""Join published anonymous samples to metadata, retaining missing rows."""
import base64
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]


def describe(metadata, archive):
    rows = list(csv.DictReader(io.StringIO(metadata.decode("utf-8"), newline="")))
    names = archive.namelist()
    expected = {r["text"] + ".txt" for r in rows}
    if len(expected) != len(rows) or len(set(names)) != len(names) or set(names) - expected:
        raise ValueError("Duplicate or unmatched sample")
    for r in rows:
        name = r["text"] + ".txt"
        r.update(available=name in names, writer_id=None)
        if r["available"]:
            raw = archive.read(name)
            lines = raw.decode("utf-8-sig").splitlines()
            r.update(sha256=hashlib.sha256(raw).hexdigest(), nonempty_lines=sum(bool(l.split()) for l in lines),
                     whitespace_tokens=sum(len(l.split()) for l in lines))
    return rows


if __name__ == "__main__":
    blob = json.loads((ROOT / "results/E979/v1/raw/entity.bin").read_bytes())
    metadata = base64.b64decode(blob["content"])
    path = ROOT / "results/E981/v1/retained_source/archive.zip"
    assert hashlib.sha256(metadata).hexdigest() == "0a7c0572a62cd51bf6a4057779a3a19e8e87fa66daad107235d0abd1e343c474"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "a4bfa58af956603ab6607227ad640e01cb695c7b492c6914488bd30f6d0aebbe"
    with ZipFile(path) as archive:
        rows = describe(metadata, archive)
    folder = ROOT / "results/E2359/admission"
    folder.mkdir(parents=True, exist_ok=True)
    (folder/"human_samples.json").write_bytes((json.dumps(rows, indent=2) + "\n").encode())
    print(Counter((r["group"], r["available"]) for r in rows))
