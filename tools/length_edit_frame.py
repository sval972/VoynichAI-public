"""Structural opportunity inventory for the within-half edit-class comparison."""
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
import json,re

from tools.sheet_coverage_frame import SOURCE,connection
from tools.conjugate_evaluation_inventory import SPANS
from tools.three_stock_frame import WHERE
from tools.three_stock_bounds import units

OUT=Path("results/feasibility/length_edits")
ALPH=set("qKTPCSFaopktfdesily rmng".replace(" ",""))
def accepted(raw):
    words=json.loads(raw or "[]")
    return all(isinstance(w,str) and re.fullmatch("[a-z]+",w) and set(units(w,True))<=ALPH for w in words)
def roster():
    manifest=json.loads(SOURCE.read_bytes())
    out=[]
    for q,(lo,hi) in SPANS.items():
        for n in range(lo,hi+1):
            group=f"f{n}"
            if n in (66,99,115) or manifest.get(group,{}).get("split") not in ("train","validation"):continue
            for p in manifest[group]["pages"]:out.append((f"{q}:{min(n,hi+lo-n)}",group,p,manifest[group]["split"]))
    return out
def frame():
    counts=Counter();wcounts={w:Counter() for w in ('IT','ZL')};per_sheet=Counter();lengths=[]
    binding=sha256()
    with connection() as db:
        db.create_function("record_hash",1,lambda b:sha256(b).hexdigest())
        db.create_function("supported",1,accepted)
        for sheet,group,page,split in roster():
            pairs=defaultdict(lambda:defaultdict(list))
            for loc,w,n,k,ok,code,h in db.execute("SELECT locus_id,source_id,json_array_length(record_json,'$.segments'),json_array_length(record_json,'$.strict_tokens'),eligible AND json_extract(record_json,'$.line_analysis_eligible'),supported(json_extract(record_json,'$.strict_tokens')),record_hash(cast(record_json AS blob)) FROM loci WHERE "+WHERE+" ORDER BY locus_id,source_id,transcriber",(page,group,split)):
                pairs[loc][w].append((n,k,ok,code))
                binding.update(json.dumps([group,page,loc,w,h]).encode()+b"\n")
            for loc,arms in pairs.items():
                counts["union_loci"]+=1
                slots=max(r[0] for rows in arms.values() for r in rows)
                counts["union_slots"]+=slots
                lengths_by_view=[]
                for w in ('IT','ZL'):
                    rows=arms.get(w,[])
                    if not rows:reason="absent"
                    elif len(rows)!=1:reason="multiple"
                    else:
                        n,k,ok,code=rows[0]
                        reason="uncertain_or_incomplete" if not ok or n!=k else "unsupported" if not code else "complete"
                    wcounts[w][reason]+=1
                    lengths_by_view.append(rows[0][0] if reason=="complete" else None)
                if lengths_by_view!=[slots,slots]:continue
                counts["paired_loci"]+=1
                counts["paired_slots"]+=slots
                interior=max(slots-3,0);a=interior//2;b=interior-a
                edges=max(a-1,0)+max(b-1,0)
                counts["edges"]+=edges
                variable=sum(k-1 for k in (a,b) if k>=3)
                counts["order_capable_edges"]+=variable
                if edges:per_sheet[sheet]+=edges
                lengths.append([sheet,group,page,split,loc,slots])
    return dict(counts=counts,witness=wcounts,sheets=per_sheet,lines=lengths,binding=binding.hexdigest())
if __name__=="__main__":
    r=frame();OUT.mkdir(parents=True,exist_ok=True);p=OUT/"frame.json"
    raw=(json.dumps(r,indent=1)+"\n").encode()
    if p.exists():assert p.read_bytes()==raw
    else:p.write_bytes(raw)
    print(r["counts"],r["witness"],len(r["sheets"]))
