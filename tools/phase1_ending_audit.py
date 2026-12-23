"""Verify frozen paired-ending results from groupwise sufficient counts."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from math import fsum,isclose,log2
from pathlib import Path


def replay(runs,folds):
    grouped=defaultdict(list)
    for r in runs:
        grouped[r["group"]].extend(tuple(w) for w in r["words"])
    rates=defaultdict(list)
    nums=Counter()
    for f in (0,1):
        words=Counter(w for g,vs in grouped.items() if folds[g]!=f for w in vs)
        tables=[Counter() for _ in range(4)]
        for w,n in words.items():
            if len(w)>1:
                length=min(len(w),8)
                for tab,k in zip(tables,((length,w[-1]),length,(length,w[-2],w[-1]),(length,w[-2]))):
                    tab[k]+=n
        last,total,pair,previous=tables
        for g,vs in grouped.items():
            if folds[g]!=f:
                continue
            freq=Counter(w for w in vs if len(w)>1)
            for role,pop in (("all",freq),("novel",{w:1 for w in freq if w not in words})):
                n=sum(pop.values())
                if not n:
                    continue
                loss,gain=[],[]
                for w,c in pop.items():
                    l=min(len(w),8)
                    p=(last[l,w[-1]]+1/65536)/(total[l]+1)
                    q=(pair[l,w[-2],w[-1]]+8*p)/(previous[l,w[-2]]+8)
                    gain.append(c*log2(q/p))
                    loss.append(-c*log2(p))
                rates[role+"_gain"].append(fsum(gain)/n)
                rates[role+"_loss"].append(fsum(loss)/n)
                nums[role]+=n
    return {k:fsum(v)/len(v) for k,v in rates.items()},nums


def main():
    key=json.loads(Path("results/feasibility/abbr_direction/opened_custody_key.json").read_bytes())
    data=json.loads(Path("results/preparation/phase1/paired_endings.json").read_bytes())
    worst=0
    for h,o in key["offers"].items():
        raw=(Path("tmp/abbr_direction_blind")/(h+".json")).read_bytes()
        assert sha256(raw).hexdigest()==o["sha256"]
        counts=key["support"][o["collection"]]["family_tokens"]
        folds={}
        mass=[0,0]
        for n in sorted(counts,key=lambda n:(-counts[n],n)):
            chosen=mass.index(min(mass))
            folds[o["groups"][n]]=chosen
            mass[chosen]+=counts[n]
        out=data["profiles"][o["collection"]+"/"+o["kind"]]["sides"]
        for i,s in enumerate(json.loads(raw)["sides"]):
            vals,nums=replay(s["runs"],folds)
            for k,v in vals.items():
                old=out[i]["values"][k]
                worst=max(abs(v-old),worst)
                assert isclose(v,old,rel_tol=1e-12,abs_tol=1e-12)
            assert all(n==out[i]["counts"][k]["words"] for k,n in nums.items())
    for r in data["results"]:
        vals=r["distances"]
        allowed=[k for k,v in vals.items() if v<=.1 and all(o-v>.025 for h,o in vals.items() if k!=h)]
        assert allowed==([] if r["call"] is None else [r["call"]])
    result=dict(offers=6,sides=12,measurements=48,graded_calls=len(data["results"]),max_abs_delta=worst)
    print(result)
    Path("results/preparation/phase1/ending_audit.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    main()
