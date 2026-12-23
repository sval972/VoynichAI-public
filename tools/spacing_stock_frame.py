"""E2392 admission. Count physical divisions without fitting or querying stocks."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path

from tools.three_stock_frame import WHERE, frame, connection
from tools.three_stock_bounds import units
from tools.spacing_stock_bounds import invariant

OUT = Path("results/E2392")


def cuts(words):
    return list(accumulate(map(len, words)))[:-1]


def inventory():
    old = json.loads(Path("results/E2389/frame.json").read_bytes())
    assert json.loads(json.dumps(frame())) == old
    material = {"raw": [], "compound": []}
    roster = {}
    totals = Counter()
    original = Counter()
    with connection() as db:
        for _,_,leaf,page,split in old["pages"]:
            groups = defaultdict(lambda: defaultdict(list))
            for loc,source,eligible,raw in db.execute(
                "SELECT locus_id,source_id,eligible,record_json FROM loci WHERE "+WHERE,
                (page,leaf,split)):
                r=json.loads(raw)
                ok=eligible and r["line_analysis_eligible"] and r["strict_tokens"] and len(r["strict_tokens"])==len(r["segments"])
                groups[loc][source].append((r, bool(ok)))
            for loc,arms in sorted(groups.items()):
                key=page+"/"+str(loc)
                assert key not in roster
                rows=[p for arm in arms.values() for p in arm]
                row=roster[key]={"union_slots":max(len(r["segments"]) for r,_ in rows)}
                if any("uncertain" in r["boundaries"] for r,_ in rows):
                    totals["union_lines_with_optional_separator"]+=1
                    row["optional_separator"]=True
                if any(len(arms[s])!=1 for s in ("IT","ZL")):
                    row["reason"]="witness multiplicity"; continue
                if not all(arms[s][0][1] for s in ("IT","ZL")):
                    row["reason"]="non-strict or ineligible"; continue
                a,b=(arms[s][0][0]["strict_tokens"] for s in ("IT","ZL"))
                if len(a)!=len(b):
                    row["reason"]="unequal token counts"; continue
                assert not row.get("optional_separator")
                agreed=[x for x,y in zip(a,b,strict=True) if x==y]
                original.update(agreed)
                totals.update(original_lines=1,original_slots=len(a),original_rank_agreements=len(agreed))
                row["rank_agreements"]=len(agreed)
                row["agreed_ranks_one_based"]=[i for i,(x,y) in enumerate(zip(a,b,strict=True),1) if x==y]
                row["reason"]="original enrollment"
                for mode in material:
                    x,y=([units(w,mode=="compound") for w in seq] for seq in (a,b))
                    stream="".join(x)
                    if stream!="".join(y):
                        row[mode]="unequal unspaced streams"; continue
                    ca,cb=cuts(x),cuts(y)
                    row[mode]={"IT":ca,"ZL":cb,"stream_sha256":sha256(stream.encode()).hexdigest()}
                    material[mode].append((key,stream,ca,cb))
    assert (totals["original_lines"],totals["original_slots"],original.total(),len(original))==(640,4980,4796,1733)
    views={}
    for mode,lines in material.items():
        retained=Counter(s[i:j] for _,s,a,b in lines for i,j in invariant(s,a,b))
        oldtypes=Counter({units(w,mode=="compound"):n for w,n in original.items()})
        certain=(retained & oldtypes)
        views[mode]={"lines":len(lines),"IT_occurrences":sum(len(a)+1 for _,_,a,_ in lines),
            "different_cut_lines":sum(a!=b for _,_,a,b in lines),
            "invariant_types":len(retained),"invariant_occurrences":retained.total(),
            "original_types_still_invariant":len(certain),"types_absent":len(oldtypes.keys()-retained.keys()),
            "excluded_occurrences_net":oldtypes.total()-certain.total(),
            "new_invariant_types":len(retained.keys()-oldtypes.keys()),
            "original_rank_counts":dict(sorted(oldtypes.items())),"invariant_counts":dict(sorted(retained.items()))}
    return material,dict(lines=roster,totals=dict(totals),views=views)


def encode(obj):
    return (json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(",",":"))+"\n").encode()


if __name__=="__main__":
    _,record=inventory()
    OUT.mkdir(exist_ok=True)
    file=OUT/"frame.json"
    data=encode(record)
    if file.exists(): assert file.read_bytes()==data
    else: file.write_bytes(data)
    print(record["totals"],sha256(data).hexdigest())
    for name,v in record["views"].items():
        print(name,{k:n for k,n in v.items() if not isinstance(n,dict)})
