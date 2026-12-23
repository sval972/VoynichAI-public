"""Exact conditional support on exposed cipher grades only, before any order score."""
from math import prod
import json
from pathlib import Path
from tools.practice_fourgram_order import LocalTypeclass, c, PINS, sha256

OUT=Path("results/preparation/phase1/actual_line_geometry")

def main():
    plan=json.loads((OUT/"shared_grade_layout.json").read_bytes())["plan"]["grade"]
    data=(c.BOX/"second.json").read_bytes()
    assert sha256(data).hexdigest()==PINS["second"]
    messages=json.loads(data)
    result={}
    for witness,column in (("IT",2),("ZL",3)):
        for author in ("Guizot","Sallust"):
            rows=[]
            for i in range(4):
                raw=messages[c.key(["query",author,i,"full"])[:24]]
                a=0;sizes=[]
                for row in plan:
                    b=a+row[column]
                    sizes.append(LocalTypeclass("".join(chr(65+x) for x in raw[a:b])).size)
                    a=b
                assert a==144
                rows.append(sizes)
            sheets=sorted({r[1] for r in plan})
            per={}
            for skip in [None,*sheets]:
                ix=[j for j,r in enumerate(plan) if r[1]!=skip]
                per[skip or "all"]=[prod(row[j] for j in ix) for row in rows]
            totals={k:prod(vals) for k,vals in per.items()}
            result[witness+"/"+author]=dict(lines=rows,retained_case_support=per,retained_joint_support=totals)
    with (OUT/"order_support.json").open("x") as f:json.dump(result,f,indent=1)
    print([(k,v["retained_joint_support"]) for k,v in result.items()])

if __name__=="__main__":main()
