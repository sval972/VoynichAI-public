"""Use archived valid ordinary-line widths for a stricter title-free opportunity ceiling."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from math import factorial,prod
from pathlib import Path


def census():
    base=Path("results/preparation/phase1")
    roster=json.loads((base/"herbal_geometry.json").read_bytes())["pages"]
    allowed={r["page"]:r for r in roster if r["individual_canvas"] and r["shared_metadata"]}
    path=Path("results/E2359/calibration_design/layout.jsonl")
    by_page=defaultdict(lambda:defaultdict(dict))
    for line in path.read_bytes().splitlines():
        r=json.loads(line)
        page=r["page"]
        if page not in allowed:
            continue
        assert r["split"]==allowed[page]["split"] and r["section"]=="H"
        assert r["ordinal"] >= 1 and r["witness"] in ("IT", "ZL")
        if r["ordinal"]==1 or r["paragraph_start"] or r["paragraph_end"]:
            continue
        old=by_page[page][r["witness"]]
        assert r["ordinal"] not in old
        old[r["ordinal"]]=(r["locator"],r["words"])
    sizes={}
    for p in allowed:
        a,b=(by_page[p][v] for v in ("IT","ZL"))
        # Sum only matched physical addresses. Text itself remains hidden.
        common=set(a)&set(b)
        assert all(a[k][0] == b[k][0] for k in common)
        sizes[p]={"joint_lower_width":sum(min(a[k][1],b[k][1]) for k in common),
                  "joint_lines":len(common),
                  "any_width":{v:sum(width for _,width in rows.values()) for v,rows in (("IT",a),("ZL",b))}}
    result={}
    for n in (1,44,64):
        chosen=[r for r in roster if sizes.get(r["page"],{}).get("joint_lower_width",0)>=n]
        sheets=defaultdict(lambda:defaultdict(list))
        for r in chosen:
            s=tuple(r["sheet"])
            sheets[s][r["leaf"]].append((r["side"],r["split"],r["records"][0][1],r["records"][0][2],
                                         sizes[r["page"]]["joint_lower_width"]//44))
        classes=Counter(tuple(sorted(tuple(sorted(v)) for v in leaves.values())) for leaves in sheets.values())
        result[n]=dict(sides=len(chosen),sheets=len(sheets),movable=sum(v for v in classes.values() if v>1),
                       swaps=sum(v//2 for v in classes.values()),permutations=prod(factorial(v) for v in classes.values()))
    data=dict(source=sha256(path.read_bytes()).hexdigest(),summary=result,sizes=sizes)
    output=base/"herbal_interior.json"
    raw=(json.dumps(data,sort_keys=True,indent=2)+"\n").encode()
    if output.exists() and output.read_bytes()!=raw:raise ValueError("interior geometry changed")
    output.write_bytes(raw)
    print(result)


if __name__=="__main__":
    census()
