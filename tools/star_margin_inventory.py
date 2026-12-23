"""Collect restricted Yale margin crops and count P0 paragraph-start flags for the star census."""
import hashlib
import json
import sqlite3
from urllib.request import urlopen

from tools.f49_tally import ROOT, DATABASE, MANIFEST


SIDES = ("f104v", "f107r", "f107v", "f112v", "f113v", "f114r")
ORIGINALS = ROOT / "data/images/star_margin_feasibility"


def rows():
    groups = json.loads(MANIFEST.read_bytes())
    catalog = json.loads((ROOT / "data/metadata/yale_canvases.json").read_bytes())["canvases"]
    with sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True) as db:
        for side in SIDES:
            group = side[:-1]
            if groups[group]["split"] != "validation" or side not in groups[group]["pages"]:
                raise ValueError("Side outside validation roster")
            canvas, = [c for c in catalog if c["label"]["none"] == [side[1:]]]
            image, = canvas["images"]
            # Exclude the facing leaf and the outer book edge. These six individual
            # canvases are surrounded by other eligible leaves in the quire.
            left, width = {"f112v": (325, 880), "f114r": (45, 525)}.get(side, (150, 570))
            url = image["service"][0]["@id"] + f"/{left},140,{width},{canvas['height']-300}/full/0/default.jpg"
            counts = dict(db.execute(
                """SELECT source_id, sum(json_extract(record_json, '$.paragraph_start'))
                   FROM loci WHERE page=? AND folio_group=? AND split='validation'
                   AND locus_type='P0' AND source_id IN ('IT','ZL') GROUP BY source_id""",
                (side, group)))
            yield side, url, counts


def collect():
    ORIGINALS.mkdir(parents=True, exist_ok=True)
    for side, url, counts in rows():
        path = ORIGINALS / (side + "_" + url.split("/")[-4] + ".jpg")
        if not path.exists():
            with urlopen(url, timeout=40) as response:
                data = response.read()
            if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
                raise ValueError("Incomplete source JPEG")
            path.write_bytes(data)
        print(side, counts, hashlib.sha256(path.read_bytes()).hexdigest(), url, flush=True)


if __name__ == "__main__":
    collect()
