"""Geometric alternatives for two inspected zodiac panels, independently of word identity."""
from collections import Counter
import json
from math import atan2,degrees
from pathlib import Path
import re

from tools.campaign_atlas_images import safe_label
from src.statistics.campaign_generators import check


def bearing(point,center):
    return degrees(atan2(point[0]-center[0],center[1]-point[1]))%360


def arc(a,b):
    return abs((a-b+180)%360-180)


def clock(row):
    zl,=[w for w in row["witnesses"] if w["source_id"]=="ZL"]
    match=re.search(r"<!(\d\d):(\d\d)>",zl["raw_text"])
    return (int(match[1])%12+int(match[2])/60)*30 if match else None


def make(panels,census):
    output=[]
    for panel in panels:
        bands=panel.get("rings",[]) + ([panel["register"]] if "register" in panel else [])
        for ring in bands:
            n=len(ring["figures"])
            if len(ring["locators"])!=n:
                raise ValueError("Inventory and locator counts differ")
            for index,ordinal in enumerate(ring["locators"]):
                id_=f"{panel['page']}.{ordinal}"
                angle=clock(census[id_])
                candidates=[]
                for j,figure in enumerate(ring["figures"]):
                    stem=f"{panel['page']}.{ring['name']}.{j+1}"
                    # Free-standing top row: preserve immediate ordinal alternatives.
                    near=(abs(index-j)<=1) if ring["name"]=="upper" else (
                        angle is not None and any(arc(bearing(pt,panel["center"]),angle)<=.65*360/n
                                                  for pt in figure.values() if pt))
                    if near:
                        for obj in ("head","star"):
                            if figure[obj] is not None:
                                candidates.append(dict(object=stem+(".figure" if obj=="head" else ".star"),
                                                       center=figure[obj]))
                output.append(dict(inscription=id_,band=ring["name"],clock_degrees=angle,candidates=candidates,
                                   selected=None,abstain=True,canvas=panel["canvas"]))
    return output


if __name__=="__main__":
    root=Path(__file__).resolve().parents[1]
    base=root/"results/E2360"
    panels=json.loads((base/"zodiac_landmarks.json").read_bytes())["panels"]
    manifest=json.loads((root/"data/metadata/folio_split.json").read_bytes())
    images={i["file"]:i for i in json.loads((base/"census_v1/images.json").read_bytes())}
    for p in panels:
        file=p["canvas"]+".jpg"
        img=images[file]
        if not safe_label(img["label"],manifest) or img["label"]!=p["page"][1:]:
            raise ValueError("Invalid source panel")
        check(root/"data/images/E2360"/file,img["sha256"])
    census={r["inscription_id"]:r for r in map(json.loads,(base/"census_v1/inscriptions.jsonl").read_bytes().splitlines())}
    rows=make(panels,census)
    (base/"zodiac_geometry.json").write_bytes((json.dumps(rows,indent=2)+"\n").encode())
    print("inscriptions",len(rows),"candidate links",sum(len(r["candidates"]) for r in rows),
          "candidate counts",dict(Counter(len(r["candidates"]) for r in rows)))
