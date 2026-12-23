"""Upper bound on distinct captioned drawing pairs, without reading any label or herbal word."""
import json
import sqlite3

from tools.f49_tally import DATABASE, MANIFEST

# Stronger Stolfi/Zandbergen correspondences recorded in ATLAS-GROUP102.
HERBAL = {"f102r1": ("f37v", "f1v"),
          "f102r2": ("f47v", "f32v", "f18v", "f23r"),
          "f102v1": ("f19r",)}


def capacity():
    manifest = json.loads(MANIFEST.read_bytes())
    result = {}
    if manifest["f102"]["split"] != "train":
        raise ValueError("Pharmaceutical leaf is outside the declared development split")
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro", uri=True) as db:
        for panel, pages in HERBAL.items():
            for page in pages:
                group = manifest[page[:-1]]
                if group["split"] not in ("train", "validation") or page not in group["pages"]:
                    raise ValueError("Ineligible herbal drawing locator")
            if panel not in manifest["f102"]["pages"]:
                raise ValueError("Unknown panel")
            counts = dict(db.execute("""SELECT source_id, count(*) FROM loci
                WHERE folio_group='f102' AND split='train' AND page=? AND locus_type='Lf'
                AND source_id IN ('IT','ZL') GROUP BY source_id""", (panel,)))
            if set(counts) != {"IT","ZL"}:
                raise ValueError("Both witness inventories required")
            result[panel] = (len(pages),counts,min(len(pages),*counts.values()))
    return result


if __name__ == "__main__":
    for panel, counts in capacity().items():
        print(panel, counts)
