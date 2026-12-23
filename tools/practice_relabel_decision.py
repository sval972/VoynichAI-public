"""Practice only. Each registered fragment/held pipeline remains separate."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
import json
import math
from pathlib import Path
from random import Random
import shutil
import sys

from tools import phase1_lock_calibration as c
from tools import passage_completion_sensitivity as cs
from tools.monitored_study_pass import run

SOURCE=c.BOX
ARCHIVE=c.OUT
OUT=Path("results/preparation/phase1/practice_relabel")
SCRATCH=Path("tmp/practice_relabel_identity_20261213")
REG=tuple(range(26))
METHODS=("trigram","frequency")
ADVERSE={"outside","switched","wrong_only","shuffled"}
NAMES=("prefix","first","second","reference","practice_key","locks","calls","predictions")
SEED="VoynichAI-20261213-practice-handle-renaming-v1"
CFG=Path("experiments/practice_relabel_pins.json")


def need(test):
    if not test:
        raise ValueError("practice invariant or integrity mismatch")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(name):
    return c.load(SOURCE/(name+".json"))


def seal(path,obj):
    with path.open("xb") as f:
        f.write(c.bytesof(obj)+b"\n")


def verify_inputs():
    pins=c.load(CFG)
    need(sys.version==pins["version"] and digest(Path(sys.executable))==pins["executable_sha256"])
    need(all(digest(Path(p))==v for p,v in pins["files"].items()))


def order(raw,registry):
    need(len(set(registry))==26 and set(registry)==set(REG))
    seen=list(dict.fromkeys(raw))
    return seen+[i for i in registry if i not in seen]


def normalized(raw,registry):
    return c.np.argsort(order(raw,registry))[raw]


def permutation(handle,draw):
    rng=Random(c.key([SEED,handle,draw]))
    return rng.sample(REG,26)


def tiny():
    raw=[4,7,4,6,4,7,4,6,6,7,6,4]*3
    p=permutation("invented",1)
    twin=[p[s] for s in raw]
    v=normalized(raw,REG)
    w=normalized(twin,REG)
    need(c.np.array_equal(v,w))
    mp=c.model([["ababcccabc"*48]*3 for _ in range(15)])
    need(c.fit(v,mp)==c.fit(w,mp))
    need(order(twin,p)==[p[x] for x in order(raw,REG)])
    cs.fixture()
    # Compare the shared joint injection with every full permutation, including both readers.
    full=Counter();small=Counter()
    for q in permutations(range(5)):
        residual=sorted((2,3,4),key=lambda s:q[s])
        idx=residual.index(3)
        full[(idx!=0,idx==2)]+=1
    for idx in range(3):
        small[(idx!=0,idx==2)]+=1
    need(all(n==40*small[k] for k,n in full.items()) and set(full)==set(small))


def identity():
    tiny()
    SCRATCH.mkdir(exist_ok=False)
    for n in ("prefix","first","second","reference","practice_key"):
        shutil.copyfile(SOURCE/(n+".json"),SCRATCH/(n+".json"))
    c.BOX=SCRATCH
    c.OUT=SCRATCH/"grade"
    c.fit_stage()
    c.release_stage()
    c.forecast()
    c.grade()
    for n in ("locks","calls","predictions"):
        need(digest(SCRATCH/(n+".json"))==digest(SOURCE/(n+".json")))
    need(digest(c.OUT/"practice.json")==digest(ARCHIVE/"practice.json"))
    return dict(exact_files=["locks","calls","predictions","practice"],tiny_passed=True)


def grade_pair(lock,calls,grade,truth):
    result=[]
    seen=set(lock["seen"])
    for j,call in enumerate(calls):
        pred=[lock["options"][call][j][0][s] if call and s in seen else None for s in grade]
        hits=sum(x==y for x,y in zip(pred,truth,strict=True))
        missing=pred.count(None)
        result.append([call,hits,len(truth)-hits-missing,missing])
    return result


def evaluate_author(author):
    need(c.load(OUT/"identity.json")["tiny_passed"] and (OUT/"identity.resources.json").exists())
    locks,first,second,inputs,answers=(read(x) for x in ("locks","first","second","prefix","practice_key"))
    models={m:c.model(v) for m,v in read("reference").items()}
    archived=read("calls")
    disclosure={(r["handle"],r["method"]):r for r in c.load(ARCHIVE/"practice_completion_sensitivity.json")}
    published={(r["author"],r["trial"],r["arm"],r["method"]):r for r in c.load(ARCHIVE/"practice.json")["rows"]}
    cases=[]
    for h,(name,i,arm,lang,truth) in sorted(answers.items()):
        if name!=author:
            continue
        lock=locks[h]
        menu,raw=inputs[h]
        seen=lock["seen"]
        need(seen==list(dict.fromkeys(raw)) and set(menu)==set(lock["options"]))
        first_raw=first[h]
        grade=second[h]
        need(list(map(len,(raw,first_raw,grade)))==[480,144,144] and len(truth)==144)
        residual=[s for s in REG if s not in seen]
        active=sorted(set(first_raw)-set(seen))
        n=math.perm(len(residual),len(active))
        need(n<=5000)
        hist=Counter()
        for imgs in permutations(residual,len(active)):
            mp=dict(zip(active,imgs))
            v=[mp.get(s,s) for s in first_raw]
            cc=tuple(cs.decision(lock,j,v,models)[0] for j in range(2))
            hist[cc]+=1
        need(sum(hist.values())==n)
        base=grade_pair(lock,archived[h],grade,truth)
        for j,m in enumerate(METHODS):
            prior=disclosure[h,m]
            need(prior["assignments"]==n and sum(f for cc,f in hist.items() if cc[j]!=base[j][0])==prior["changed"])
            r=published[author,i,arm,m]
            need(base[j]==[r[k] for k in ("call","correct","wrong","abstained")])
        draws=[]
        for draw in range(1,13):
            p=permutation(h,draw)
            rfit,radmit,rgrade=([p[x] for x in block] for block in (raw,first_raw,grade))
            need(set(rfit)=={p[x] for x in seen} and c.np.array_equal(normalized(raw,REG),normalized(rfit,REG)))
            canonical=order(raw,REG)
            named=order(rfit,REG)
            carried=order(rfit,p)
            need(carried==[p[x] for x in canonical])
            # Inverse lookup transports a renamed cipher ID into the original chart slot.
            transport=dict(zip(named,canonical,strict=True))
            pull=[transport[p[x]] for x in REG]
            need(all(pull[x]==x for x in seen))
            delta=[[sum(opts[j][0][pull[x]]!=opts[j][0][x] for x in residual) for j in range(2)]
                    for opts in lock["options"].values()]
            calls=[];kept=[]
            for j in range(2):
                cc=cs.decision(lock,j,[transport[x] for x in radmit],models)[0]
                calls.append(cc)
                co=dict(zip(carried,canonical,strict=True))
                need([co[x] for x in rgrade]==grade and [co[x] for x in radmit]==first_raw)
                kept.append(cs.decision(lock,j,[co[x] for x in radmit],models)[0])
            need(kept==archived[h] and tuple(calls) in hist)
            need(all(transport[x]==s for x,s in zip(rgrade,grade,strict=True) if s in seen))
            draws.append(dict(draw=draw,absent_mapping_changes=delta,rows=grade_pair(lock,calls,grade,truth)))
        cases.append(dict(author=name,trial=i,arm=arm,language=lang,menu_keys=list(lock["options"]),
                          seen=len(seen),active_absent=len(active),assignments=n,baseline=base,winners=lock["winner"],
                          draws=draws,outputs=[dict(weight=k,rows=grade_pair(lock,cc,grade,truth)) for cc,k in hist.items()]))
    need(len(cases)==(4 if author=="Villani" else 18))
    return dict(cases=cases)


def mark_full(rows,language):
    # One author's four jointly graded offers; same draw for both methods on each offer.
    return (sum(bool(t[0][0]) for t in rows)>=3 and all(t[0][0]==language and t[0][1]>=116 for t in rows if t[0][0])
            and sum(t[0][1]-t[1][1] for t in rows)>=58)


def finish():
    cases=[r for a in ("Guizot","Sallust","Villani") for r in c.load(OUT/(a+".json"))["cases"]]
    need(len(cases)==40)
    def mark(out):
        for a,language in (("Guizot","F"),("Sallust","L")):
            if not mark_full([r for case,r in zip(cases,out) if case["author"]==a and case["arm"]=="full"],language):
                return False
        return all(not r[0][0] for case,r in zip(cases,out) if case["arm"] in ADVERSE)
    base=mark([r["baseline"] for r in cases])
    need(base==c.load(ARCHIVE/"practice.json")["passed"])
    draws=[mark([r["draws"][i]["rows"] for r in cases]) for i in range(12)]
    probs={}
    for a,language in (("Guizot","F"),("Sallust","L")):
        sub=[r for r in cases if r["author"]==a and r["arm"]=="full"]
        den=math.prod(r["assignments"] for r in sub)
        num=sum(math.prod(v["weight"] for v in choice) for choice in product(*(r["outputs"] for r in sub))
                if mark_full([v["rows"] for v in choice],language))
        probs[a]=Fraction(num,den)
    probs["adverse"]=math.prod(Fraction(sum(v["weight"] for v in r["outputs"] if not v["rows"][0][0]),
                                       r["assignments"]) for r in cases if r["arm"] in ADVERSE)
    ranges={}
    for a in ("Guizot","Sallust","Villani","ALL"):
        rr=[r for r in cases if a=="ALL" or r["author"]==a]
        for j,m in enumerate(METHODS):
            ranges[a+"_"+m]={}
            for k,col in enumerate(("correct","wrong","abstained"),1):
                vals=[[v["rows"][j][k] for v in r["outputs"]] for r in rr]
                ranges[a+"_"+m][col]=[sum(map(min,vals)),sum(map(max,vals))]
    seen=[]
    for r in cases:
        if len(r["outputs"])>1:
            seen.append(dict(author=r["author"],trial=r["trial"],arm=r["arm"],baseline=r["baseline"],outputs=r["outputs"],
                             changed_draws=[d["draw"] for d in r["draws"] if d["rows"]!=r["baseline"]]))
    return dict(identity=base,draw_pass=draws,exact_probability=str(math.prod(probs.values())),components={k:str(v) for k,v in probs.items()},
                full_ranges=ranges,variable=seen,all_cases=40,
                draws_absent_mapping_changes=sum(any(any(x) for x in d["absent_mapping_changes"]) for r in cases for d in r["draws"]))


if __name__=="__main__":
    verify_inputs()
    mode=sys.argv[1]
    need(mode in ("identity","Guizot","Sallust","Villani","summary"))
    OUT.mkdir(parents=True,exist_ok=True)
    def work():
        if mode=="identity":
            return identity()
        if mode=="summary":
            return finish()
        return evaluate_author(mode)
    run(OUT,mode,work,cpu_cap=45,memory_cap=256*1024**2)

