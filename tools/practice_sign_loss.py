"""Hypothetical sign loss on the exposed 8 positives and 24 adverse controls only."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import sys

from tools import practice_relabel_decision as prior
from tools import phase1_lock_calibration as c
from tools import passage_completion_sensitivity as cs
from tools.monitored_study_pass import run

OUT=Path("results/preparation/phase1/practice_noise")
SEED="VoynichAI-20261213-written-sign-loss-v1"
CAP=90
need=prior.need


def apply_faults(raw, faults):
    kept=[];mapping=[];subs=0
    for i,(s,(deleted,jump)) in enumerate(zip(raw,faults,strict=True)):
        if deleted:
            continue
        need(0<=jump<=25)
        kept.append((s+jump)%26)
        mapping.append(i)
        subs+=int(jump!=0)
    return kept,mapping,subs


def draw(raw,block,handle,role):
    def stream(kind):
        return Random(c.key([SEED,block,handle,role,kind]))
    drop=stream("deletion");sub=stream("substitution");offset=stream("different-handle")
    plan=[]
    for _ in raw:
        deleted=drop.randrange(20)==0
        jump=offset.randrange(1,26) if not deleted and sub.randrange(50)==0 else 0
        plan.append((deleted,jump))
    return apply_faults(raw,plan)


def aligned(pred,idx,truth):
    need(len(pred)==len(idx) and idx==sorted(set(idx)) and all(0<=j<len(truth) for j in idx))
    padded=[None]*len(truth)
    for v,i in zip(pred,idx,strict=True):
        padded[i]=v
    good=sum(x==y for x,y in zip(padded,truth,strict=True))
    wrong=sum(x is not None and x!=y for x,y in zip(padded,truth,strict=True))
    ans=[good,wrong,padded.count(None)]
    need(sum(ans)==len(truth))
    return ans


def small_cases():
    s,idx,n=apply_faults([1,25,7,9],[(True,0),(False,1),(False,0),(True,0)])
    need(s==[0,7] and idx==[1,2] and n==1)
    need(aligned([0,7],idx,[1,25,7,9])==[1,1,2])
    need(aligned([None,None],idx,[1,25,7,9])==[0,0,4])
    need(aligned([],[],[5,7])==[0,0,2])
    need(all((s+j)%26!=s for s in range(26) for j in range(1,26)))


def reader(raw,menu,first,grade,models):
    # Only recorded cipher signs, candidate menu and reference features cross this interface.
    seen=list(dict.fromkeys(raw))
    if len(raw)<3 or len(first)<3:
        return [None,None],{},seen,[[None]*len(grade) for _ in prior.METHODS]
    inv=c.np.argsort(prior.order(raw,prior.REG))
    opt={}
    for lang in menu:
        opt[lang]=[(c.np.asarray(k)[inv].tolist(),strength,tied)
                   for k,strength,tied in c.fit(inv[raw],models[lang])]
    win=[]
    for j in range(2):
        high=max(rows[j][1] for rows in opt.values())
        winners=[m for m,rows in opt.items() if rows[j][1]==high]
        win.append(winners[0] if len(winners)==1 and not opt[winners[0]][j][2] else None)
    lock=dict(options=opt,winner=win,seen=seen)
    calls=[cs.decision(lock,j,first,models)[0] for j in range(2)]
    return calls,opt,seen,[[opt[m][j][0][s] if m and s in seen else None for s in grade] for j,m in enumerate(calls)]


def measure(block):
    small_cases()
    prefix,first,second,answers=(prior.read(n) for n in ("prefix","first","second","practice_key"))
    archived=prior.read("locks") if block==0 else None
    models={m:c.model(r) for m,r in prior.read("reference").items()}
    baseline={(r["author"],r["trial"],r["arm"],r["method"]):r for r in c.load(prior.ARCHIVE/"practice.json")["rows"]}
    rows=[]
    for h,(a,t,mode,lang,truth) in sorted(answers.items()):
        if mode not in prior.ADVERSE|{"full"}:
            continue
        menu,raw=prefix[h]
        clean=[raw,first[h],second[h]]
        need(list(map(len,clean))==[480,144,144] and len(truth)==144)
        obs=[];loss=[];subs=[];sites=[]
        for stage,data in enumerate(clean):
            s,idx,n=draw(data,block,h,stage) if block else (data,list(range(len(data))),0)
            obs.append(s);loss.append(len(data)-len(s));subs.append(n)
            if stage==2:
                sites=idx
        if block:
            calls,opt,seen,pr=reader(obs[0],menu,obs[1],obs[2],models)
        else:
            lock=archived[h];opt=lock["options"];seen=lock["seen"]
            calls=[cs.decision(lock,j,obs[1],models)[0] for j in range(2)]
            pr=[[opt[m][j][0][s] if m and s in seen else None for s in obs[2]] for j,m in enumerate(calls)]
        scores=[aligned(p,sites,truth) for p in pr]
        forced=None
        if mode=="full":
            forced=[aligned([opt[lang][j][0][s] if s in seen and lang in opt else None for s in obs[2]],sites,truth) for j in range(2)]
            need(forced[0][2]==forced[1][2])
        if not block:
            for j,m in enumerate(prior.METHODS):
                r=baseline[a,t,mode,m]
                need([calls[j],*scores[j]]==[r[k] for k in ("call","correct","wrong","abstained")])
        rows.append(dict(author=a,trial=t,arm=mode,language=lang,deleted=loss,substituted=subs,calls=calls,
                         scores=scores,forced_true_language=forced))
    need(len(rows)==32)
    marks={}
    for a in ("Guizot","Sallust"):
        rs=[r for r in rows if r["author"]==a and r["arm"]=="full"]
        marks[a]=prior.mark_full([[[r["calls"][j],*r["scores"][j]] for j in range(2)] for r in rs],rs[0]["language"])
    adverse=[r for r in rows if r["arm"] in prior.ADVERSE]
    need(len(adverse)==24)
    bad=sum(r["calls"][0] is not None for r in adverse)
    return dict(block=block,rows=rows,author_marks=marks,adverse_admissions=bad,passed=all(marks.values()) and bad==0)


def summarize():
    docs=[c.load(OUT/(str(i)+".json")) for i in range(9)]
    def group(rows):
        return dict(released=sum(r["calls"][0] is not None for r in rows),
                    exact=sum(r["scores"][0][0] for r in rows),wrong=sum(r["scores"][0][1] for r in rows),
                    abstained=sum(r["scores"][0][2] for r in rows),
                    forced=[[sum(r["forced_true_language"][j][k] for r in rows) for k in range(3)] for j in range(2)]
                    if rows[0]["arm"]=="full" else None)
    groups=[{a:group([r for r in d["rows"] if r["author"]==a and r["arm"]=="full"]) for a in ("Guizot","Sallust")} for d in docs]
    by_passage=[]
    for i,r in enumerate(docs[0]["rows"]):
        rr=[d["rows"][i] for d in docs[1:]]
        need(all((v["arm"],v["author"],v["trial"])==(r["arm"],r["author"],r["trial"]) for v in rr))
        by_passage.append(dict(author=r["author"],trial=r["trial"],arm=r["arm"],clean=group([r]),noisy=group(rr),
                               correct_per_block=[v["scores"][0][0] for v in rr]))
    return dict(positive_by_block=groups,author_marks=[d["author_marks"] for d in docs],
                false_by_block=[d["adverse_admissions"] for d in docs],passed=[d["passed"] for d in docs],
                by_passage=by_passage)


if __name__=="__main__":
    prior.verify_inputs()
    pins=c.load(Path("experiments/practice_noise_pins.json"))
    need(all(prior.digest(Path(k))==v for k,v in pins.items()))
    m=sys.argv[1];need(m in [str(i) for i in range(9)]+["summary"])
    OUT.mkdir(parents=True,exist_ok=True)
    if m not in ("0","summary"):
        need((OUT/"0.resources.json").is_file())
    run(OUT,m,summarize if m=="summary" else lambda:measure(int(m)),cpu_cap=CAP,memory_cap=256*1024**2)

