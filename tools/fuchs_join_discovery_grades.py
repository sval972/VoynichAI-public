"""After the image scores have been locked, open only the discovery key."""
import hashlib
import json
import platform

import cv2
from fuchs_masked_impressions import FILES, ROOT, LATIN, GERMAN

# The two additional German cuts are the fourth of chapter VII and third of XI.
# The pairing below records the printed attributions cross-checked on the scans.
DOCUMENTARY = dict(zip([543000+i for i in LATIN],
                       [529000+i for i in GERMAN if i not in (462,477)], strict=True))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def strongest(row):
    high = max(row.values())
    best = [k for k,v in row.items() if v == high]
    return best[0] if high>0 and len(best)==1 else None


def evaluate():
    path = ROOT/"locked_image_scores.json"
    scores = json.loads(path.read_bytes())
    key = json.loads((FILES/"custody.json").read_bytes())
    rows = {key[a]["canvas"]:{key[b]["canvas"]:v[0] for b,v in row.items()}
            for a,row in scores.items()}
    reverse = {b:strongest({a:row[b] for a,row in rows.items()})
               for b in next(iter(rows.values()))}
    grades = []
    for a,row in sorted(rows.items()):
        b = strongest(row)
        grades.append({"latin":a,"printed_counterpart":DOCUMENTARY[a],"top":b,
                       "right_score":row[DOCUMENTARY[a]],"admitted":b if reverse.get(b)==a else None,
                       "geometric_passes":sum(v>0 for v in row.values())})
    accepted = {g["admitted"]:g["latin"] for g in grades if g["admitted"]}
    result = {"score_sha256":digest(path),"python":platform.python_version(),"opencv":cv2.__version__,
              "grades":grades,"german_only":{b:accepted.get(b) for b in [529462,529477]},
              "true_passing_geometry":sum(g["right_score"]>0 for g in grades),
              "rival_passing_geometry":sum(g["geometric_passes"]-(g["right_score"]>0) for g in grades)}
    (ROOT/"discovery_replay.json").write_text(json.dumps(result,indent=2)+"\n")
    (ROOT/"discovery_image_key.json").write_text(json.dumps(key,sort_keys=True,indent=2)+"\n")
    receipts = []
    for f in sorted(FILES.iterdir()):
        if f.suffix in (".json",".xml") and f.stem.isdigit():
            url = (f"https://www.e-rara.ch/i3f/v20/{f.stem}/manifest" if f.suffix==".json" else
                   f"https://www.e-rara.ch/bau_1/download/ftpack/alto/{f.stem}")
        elif f.suffix==".jpg" and f.stem.isdigit():
            url = f"https://www.e-rara.ch/i3f/v20/{f.stem}/full/760,/0/default.jpg"
        else:
            continue
        receipts.append({"file":f.name,"url":url,"date_utc":"2026-12-03",
                         "licence":"Public Domain Mark 1.0 (UB Basel via e-rara)",
                         "bytes":f.stat().st_size,"sha256":digest(f)})
    (ROOT/"sources.json").write_text(json.dumps(receipts,indent=2)+"\n")


if __name__=="__main__":
    evaluate()
