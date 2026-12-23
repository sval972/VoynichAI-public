"""Known lexical recurrence and productive copying at genuine cross-group volume."""
from pathlib import Path
from random import Random
import json,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics import causal_generator_study as study


def rows(nr,nw,ng,truth):
    rng=Random(2258341);out=[]
    for i in range(nr):
        g=i%ng;k=i//ng
        group=f"g{g:02}";page=group+"r";v=rng.randrange(2);part=rng.randrange(10)
        if truth=="lexical":
            prefix="h"+chr(97+part)+"tt"
            donor=prefix+"ab"[v];child=prefix+("ab","ba")[v^(part%2)]
        else:
            prefix="h"+chr(97+g//26)+chr(97+g%26)+chr(97+part)+"t"
            donor=prefix+"ab"[v];child=donor+"x"
        width=nw//nr+int(i<nw%nr)
        words=(donor,child,*(("zzz",)*(width-2)))
        out.append(dict(words=words,locus=page+"."+str(k),page=page,group=group,fold=g%5,start=k))
    return sorted(out,key=lambda r:(r["page"],r["start"],r["locus"]))


def main():
    results={}
    for truth in ("lexical","productive"):
        group={}
        for v,nr,nw,ng in (("ZL_EVA",682,5000,43),("IT_EVA",1575,12676,45)):
            start=time.monotonic()
            r=study.evaluate_view(rows(nr,nw,ng,truth),v,False,cohorts=1)
            group[v]=r
            print(truth,v,r["contrasts"]["ALL/LEX-EDIT"],time.monotonic()-start,flush=True)
        tag=study.decision(group)
        results[truth]=dict(verdict=tag,
            views={v:dict(contrast=d["contrasts"]["ALL/LEX-EDIT"],support=d["contrasts"]["DIFFERENTIAL/LEX-EDIT"],
                       rates=[f["rates"] for f in d["fits"].values()]) for v,d in group.items()})
    p=Path(sys.argv[1]);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("x",encoding="utf8") as f:json.dump(results,f,indent=2)


if __name__=="__main__":main()
