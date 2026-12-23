"""Merge explicit visual alternatives with the transcription census without collapsing witnesses."""
import json
import argparse
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/"results/E2360"


def merge(inscriptions, review, images):
    known = {r["inscription_id"]:r for r in inscriptions}
    if len(known)!=len(inscriptions):
        raise ValueError("Duplicate inscription")
    canvases={r["file"].split(".")[0]:r for r in images}
    visited=set()
    rows=[]
    for r in review["inscriptions"]:
        ident=r["id"]
        img=canvases[r["canvas"]]
        source=known[ident]
        physical = re.fullmatch(r"f(\d+[rv])\d*",source["page"])
        compatible = physical and img["label"] in (physical[1],physical[1]+" (part)")
        if ident in visited or not compatible or not r["no_assignment"]:
            raise ValueError("Invalid review linkage")
        owners=[o["id"] for o in r["owners"]]
        if len(owners)!=len(set(owners)) or r["selection"] is not None and r["selection"] not in owners:
            raise ValueError("Invalid candidate set")
        visited.add(ident)
        for owner in [*r["owners"],{"id":None,"basis":"abstention available"}]:
            rows.append(dict(inscription_id=ident,page=source["page"],object_id=owner["id"],basis=owner["basis"],
                             selected=owner["id"] is not None and owner["id"]==r["selection"],decision=r["decision"],
                             image_sha256=img["sha256"],roi=r["roi"]))
    for ident,r in known.items():
        if ident not in visited:
            rows.append(dict(inscription_id=ident,page=r["page"],object_id=None,basis="transcription locator only",
                             selected=False,decision="abstain",image_sha256=None,roi=None))
    return rows


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--version",type=int,choices=(2,3,4),default=4)
    version=parser.parse_args().version
    inscriptions=[json.loads(s) for s in (BASE/"census_v1/inscriptions.jsonl").read_bytes().splitlines()]
    review=json.loads((BASE/f"visual_review_v{version}.json").read_bytes())
    images=json.loads((BASE/"census_v1/images.json").read_bytes())
    rows=merge(inscriptions,review,images)
    (BASE/f"relations_v{version}.jsonl").write_bytes(b"".join((json.dumps(r,sort_keys=True)+"\n").encode() for r in rows))
    print("distinct inscriptions",len({r["inscription_id"] for r in rows}),"candidate objects",
          len({r["object_id"] for r in rows if r["object_id"]}),"selected pairs",sum(r["selected"] for r in rows))
