import json
from pathlib import Path

from src.statistics.campaign_vessel_labels import calculate, observations


if __name__=="__main__":
    root=Path(__file__).resolve().parents[1]/"results/E2360"
    census=[json.loads(s) for s in (root/"census_v1/inscriptions.jsonl").read_bytes().splitlines()]
    visual=json.loads((root/"visual_review_v4.json").read_bytes())
    report={w:calculate(observations(census,visual,w)) for w in ("ZL","IT")}
    (root/"enclosed_label_check.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())
    for w,r in report.items():
        print(w,r["accuracy"],r["group_flip"],{g:(v["objects_tested"],v["accuracy"]) for g,v in r["groups"].items()})
