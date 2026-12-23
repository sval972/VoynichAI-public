"""Known-truth complete 43-group check on the local conflict randomization."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics import local_conflict_chance as study


def make_records(nr,nw,truth):
    rows=[]
    for i in range(nr):
        g=i%43;block=i//43
        n=nw//nr+int(i<nw%nr)
        if block<2:
            a=["p"+"a"*k+"p" for k in range(1,5)]
            b=["p"+"b"*k+"p" for k in range(1,5)]
            if truth=="frequent":
                b[3]="z"*(len(b[3])+2);a[3]="z"*(len(a[3])+2)
            words=(a[:3]+b[3:] if block==0 else b[:3]+a[3:])
        else:words=[]
        words+=["z"*11]*(n-len(words))
        rows.append(dict(page=f"p{g}",group=f"g{g}",words=tuple(words)))
    return rows


def run():
    result={}
    for truth in ("organized","frequent"):
        data={v:make_records(679,n,truth) for v,n in (("ZL_EVA",4968),("IT_EVA",5023))}
        out=study.evaluate(data,False,lambda *_:None)
        summary={}
        for v,models in out.items():
            s=models["ENDS"]
            assert s["status"]==("UNUSUAL_ABSENCE" if truth=="organized" else "COMMON_BY_EXACT_BOUND")
            assert s["compatible_triple_excess"]
            summary[v]={mode:dict(status=m["status"],triple=m["compatible_triple_excess"],full=m["cases"]["FULL"]) for mode,m in models.items()}
        result[truth]=summary
    p=Path("results/preparation/20261123_local_conflict_chance/known.json");p.parent.mkdir(exist_ok=True,parents=True)
    with p.open("x",encoding="utf8") as f:json.dump(result,f,indent=2)
    print(json.dumps(result["organized"]["ZL_EVA"]["ENDS"]))


if __name__=="__main__":run()
