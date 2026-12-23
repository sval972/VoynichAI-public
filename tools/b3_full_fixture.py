"""Generate invented, setting-distinct profiles with the actual multiplicities and roster scale."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys

from src.statistics.campaign_books import seed_for
from src.statistics.campaign_calibration import PMFS
from tools.b3_r02_transport import execute_pass, runtime
from tools.phase1_b3_custody import FAMILIES, schedule, WORKS
from tools.phase1_fitted_setting_support import stages


def inputs():
    # No historical file, layout label or seed is used here.
    seeds = iter(range(213321,213359))
    plan = dict(roles=dict(zip(WORKS,("reference","band","challenge","challenge"))),
                stage_seeds={w:[next(seeds) for _ in range(n)] for w,n in zip(WORKS,(12,6,10,10))})
    rows = schedule(plan)
    grouped={r["sig"]:r for r in rows}
    assert len(rows)==276 and len(grouped)==174
    windows=[dict(page=f"page{i}",run=0,start=i*200,stop=(i+1)*200) for i in range(152)]
    geom={w:dict(windows=windows) for w in WORKS}
    profiles={}
    for sig,r in grouped.items():
        rng=Random(int(sig,16))
        f=r["family"]
        family_index=(*FAMILIES,"delete").index(f)
        setting=stages().get(f,["matched"]).index(r["setting"])
        center=2*family_index+0.23*setting+rng.uniform(-.03,.03)
        base={}
        for k in range(1,28):
            if k in PMFS:
                v=[rng.uniform(.1,1)+(.3 if j==family_index else 0) for j in range(8)]
                base[str(k)]={str(j):x/sum(v) for j,x in enumerate(v)}
            elif k==13:
                base["13"]={str(j):center+rng.random()*.02 for j in range(6)}
            else:
                base[str(k)]=center+rng.random()*.02
        views={}
        for w in ("IT","ZL"):
            views[w]={}
            for ver in ("original","joint"):
                def view():
                    return {k:v if isinstance(v,dict) else v+rng.uniform(.001,.005) for k,v in base.items()}
                views[w][ver]=dict(lines=2600,groups=70,openings=140,predictive_support={"25":{"groups":36}},
                                   statistics=view(),omissions=[view() for _ in range(4)])
        h=sha256(("invented book/"+sig).encode()).hexdigest()
        blocks={str(i):seed_for("uncertainty",str(i))%4 for i in range(70)}
        profiles[sig]=dict(book=h,profiles=views,details=dict(consumed={p["page"]:150+family_index for p in windows}),
                           groups={w:dict(blocks=blocks,opening_only=[]) for w in views})
    return rows,profiles,geom


if __name__=="__main__":
    mode, attempt=sys.argv[1:]
    assert attempt.isdecimal() and len(attempt)==2
    root=Path("tmp")/("b3_r02_full_"+attempt)
    root.mkdir(exist_ok=True)
    runtime()
    execute_pass(root,mode,inputs,True)
