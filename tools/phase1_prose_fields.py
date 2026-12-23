"""Compare eligible herbal fields by metadata and unlabelled width alone."""
from collections import Counter,defaultdict
import json
from math import factorial,prod
from pathlib import Path
import sqlite3

BASE=Path("results/preparation/phase1")


def census():
    roster=json.loads((BASE/"herbal_geometry.json").read_bytes())["pages"]
    roles=Counter()
    widths=defaultdict(dict)
    sql="""
    SELECT source_id,locus_type,json_extract(record_json,'$.locus_number'),
        json_extract(record_json,'$.locator'),json_extract(record_json,'$.paragraph_start'),
        EXISTS(SELECT 1 FROM json_each(record_json,'$.line_analysis_exclusions') WHERE value='linked_fragment'),
        json_array_length(record_json,'$.segments')
    FROM loci WHERE page=? AND split=? AND folio_group=? AND source_id IN ('IT','ZL')
      AND json_extract(record_json,'$.invalid_locus')=0
    """
    with sqlite3.connect(Path("data/processed/corpus.sqlite3").resolve().as_uri()+"?mode=ro",uri=True) as con:
        con.execute("PRAGMA query_only=ON")
        for page in roster:
            if not page["individual_canvas"] or not page["shared_metadata"]:continue
            assert page["split"] in ("train","validation") and page["leaf"]<=66
            rows=con.execute(sql,(page["page"],page["split"],"f"+str(page["leaf"]))).fetchall()
            for w,role,*_ in rows:roles[w,role]+=1
            for mode in ("all_recorded","ordinary","ordinary_no_openers"):
                values={w:defaultdict(list) for w in ("IT","ZL")}
                for w,role,num,loc,opening,linked,n in rows:
                    if mode!="all_recorded" and (role not in ("P0","P1") or loc not in ("@","+","*") or linked):
                        continue
                    if mode=="ordinary_no_openers" and (num==1 or opening!=0):
                        continue
                    values[w][num,role].append(n)
                a,b=values["IT"],values["ZL"]
                common=[k for k in a.keys()&b.keys() if len(a[k])==len(b[k])==1]
                widths[mode][page["page"]]=sum(min(a[k][0],b[k][0]) for k in common)
    counts={}
    for mode,wide in widths.items():
        for floor in (1,44,64):
            blocks=defaultdict(lambda:defaultdict(list))
            for p in roster:
                n=wide.get(p["page"],0)
                if n>=floor:
                    blocks[tuple(p["sheet"])][p["leaf"]].append(
                        (p["side"],p["split"],*p["records"][0][1:3],n//44))
            freq=Counter(tuple(sorted(tuple(sorted(v)) for v in leaves.values())) for leaves in blocks.values())
            counts[f"{mode}_{floor}"]=dict(sides=sum(x>=floor for x in wide.values()),sheets=len(blocks),
                exchangeable_sheets=sum(n for n in freq.values() if n>1),disjoint_swaps=sum(n//2 for n in freq.values()),
                permutations=prod(factorial(n) for n in freq.values()))
    return dict(roles={"/".join(k):v for k,v in roles.items()},counts=counts,widths=widths)


if __name__=="__main__":
    result=census()
    data=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    path=BASE/"prose_fields.json"
    if path.exists():assert path.read_bytes()==data
    else:path.write_bytes(data)
    print(result["roles"],result["counts"])
