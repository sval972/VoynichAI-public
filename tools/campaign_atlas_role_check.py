from pathlib import Path
import json
from src.statistics.campaign_atlas_roles import compare


if __name__=="__main__":
    folder=Path(__file__).resolve().parents[1]/"results/E2360"
    pages=[json.loads(s) for s in (folder/"census_v1/pages.jsonl").read_bytes().splitlines()]
    groups={r["page"]:r["group"] for r in pages if r["stratum"]=="pharmaceutical"}
    rows=[json.loads(s) for s in (folder/"census_v1/inscriptions.jsonl").read_bytes().splitlines()]
    results={w:compare(rows,w,groups) for w in ("ZL","IT")}
    (folder/"container_role_check.json").write_bytes((json.dumps(results,indent=2)+"\n").encode())
    for w,r in results.items():
        print(w,sum(len(g["pairs"]) for g in r["groups"].values()),r["rates"],r["accuracy"],r["one_sided_group_flip"])
