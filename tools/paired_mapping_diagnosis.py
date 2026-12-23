"""Separate the two supplied-key interventions on eight already exposed positives."""
from itertools import combinations
from pathlib import Path
from random import Random
import numpy as np

from tools import paired_forecast_key_diagnostic as old
from tools import paired_law_practice as p
from tools.monitored_study_pass import run

ARCHIVE = "d3ee32caa4b3164dd91324bdc32b75cd3d0ab48fa810a6603363cff971ac09e0"
OUT = Path("results/preparation/phase1/paired_mapping_diagnosis")


def swaps(key, seen, score):
    base = score(key)
    better = equal = total = 0
    for a,b in combinations(range(len(key)),2):
        if a not in seen and b not in seen:
            continue
        changed = key.copy()
        changed[a],changed[b] = key[b],key[a]
        value = score(changed)
        total += 1
        better += value > base
        equal += value == base
    return dict(tested=total, better=better, tied=equal, worse=total-better-equal)


def diagnosis():
    # Both original endpoints, all four competitors, admissions and full-key provenance.
    archive=old.pinned(old.OUT/"verified.json",ARCHIVE)
    old.need(old.main()==archive)
    old.need(swaps([0,1,2],{0},lambda k: -int(k[0]==0))==dict(tested=2,better=2,tied=0,worse=0))
    old.need(swaps(list(range(4)),{1,2},lambda k: 5)==dict(tested=5,better=0,tied=5,worse=0))
    layout=old.pinned(p.BASE/"shared_grade_layout.json",p.LAYOUT_SHA)["plan"]
    data={n:old.pinned(p.c.BOX/(n+".json"),h) for n,h in {**p.PINS,
          "first":"ff9436547596751695f06d4e8c0515367b18d31265af99bebf35a4d6bb3c65bd"}.items()}
    refs=p.references(data["reference"],[r[2] for r in layout["admission"]])
    cache={}
    records=[]
    for prior in archive["rows"]:
        a,i=prior["author"],prior["trial"]
        lang={"Guizot":"F","Sallust":"L"}[a]
        handle=p.c.key(["query",a,i,"full"])[:24]
        menu,pre=data["prefix"][handle]
        enc=list(range(26))
        Random(p.c.key(["enc",a,i,"full"])).shuffle(enc)
        for k,w in enumerate(p.VIEWS):
            baseline=prior["views"][w]
            f=p.fragment(pre,[r[2] for r in layout["fitting"][w]])
            adm=p.fragment(data["first"][handle],[r[k+2] for r in layout["admission"]])
            lock=p.fit_admit(f,adm,range(26),refs,menu,cache)
            tran=lock["transport"]
            dec=np.argsort([tran[x] for x in enc])
            lines=p.fragment(data["second"][handle],[r[3] for r in layout["grade"]])
            if w=="IT":
                lines[2]=np.append(lines[2],lines[2][-1])
                lines[4]=lines[4][:-1]
            y=[np.array([tran[x] for x in line]) for line in lines]
            seen=set(lock["seen"])
            model=refs[lang]["model"]
            fitkey=np.array(lock["keys"][lang])
            old.same(old.marginal(y,fitkey,seen,model),baseline["ungated_fitted"])
            old.same(old.conditional_score(y,dec,model),baseline["given_key"])
            mid=old.marginal(y,dec,seen,model)
            independent,_=p.reference_log(y,dec,sorted(seen),model)
            old.same(independent,mid)
            events=p.events(lock["prefix"])
            ints=refs[lang]["integer"]
            old.need(np.issubdtype(ints.dtype,np.integer))
            def score(key):return int(ints[tuple(key[events])].sum(dtype=np.int64))
            fit_score,gen_score=score(fitkey),score(dec)
            choices=cache[(tuple(np.concatenate(lock["prefix"])),tuple(map(len,lock["prefix"])))]
            expected,high,ambiguous=choices[lang]
            old.need(list(expected)==list(fitkey) and fit_score/len(events.T)/1e6==high)
            rivals=baseline["rivals"]
            log_ratios=[mid-r for r in rivals]
            records.append(dict(author=a,trial=i,view=w,events=sum(len(row)-2 for row in y),
                seen=len(seen),prefix_events=events.shape[1],fit_score=fit_score,generating_score=gen_score,
                swapped=swaps(dec,seen,score),ambiguity=bool(ambiguous),admitted=lock["call"],
                supplied_language=lang,fitted_log=baseline["ungated_fitted"],seen_log=mid,full_log=baseline["given_key"],
                rivals=rivals,seen_log_ratios=log_ratios,seen_gain=mid-baseline["ungated_fitted"],
                residual_gain=baseline["given_key"]-mid,seen_pass=bool(min(log_ratios)>=p.MIN_LOG),
                fitted_pass=baseline["fitted_pass"],full_pass=baseline["given_pass"],original_pass=baseline["archived_pass"]))
    return dict(replayed_sha256=ARCHIVE,rows=records)


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=False)
    run(OUT,"comparison",diagnosis,cpu_cap=120,memory_cap=512*1024**2)

