"""Compare a cross-role equality bound in paired historical writing."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1981 as historical
from tools import E1986 as roles

base,page,encode=historical.base,historical.page,historical.encode
history=historical.history
ref,bounds=roles.ref,roles.prior
SOURCE,FORMS=historical.SOURCE,historical.FORMS
OUT="results/E1989"
REG="data/metadata/E1989_registration.json"
PROTOCOL="experiments/E1989_HISTORICAL_ROLE_SYMMETRY_PROTOCOL.md"
CODE="tools/E1989.py"
EXACT_GRAPH=SimpleNamespace(neighbors=({},{}))
AREA=bounds.AREA


def lines_from(raw,audit,budget,owned):
    rows=defaultdict(lambda:defaultdict(list))
    stats=Counter()
    missing=Counter()
    bypage=defaultdict(sha256)
    seen=set()
    prev=-1
    for i,line in enumerate(raw.splitlines()):
        if i%128==0:
            budget()
        r=json.loads(line)
        p,l=r["page_event_path"],r["line_event_path"]
        rid,start=r["record_id"],r["byte_start"]
        assert start>prev and rid not in seen
        prev=start
        seen.add(rid)
        bypage[p or ""].update(line+b"\n")
        status=r["status"]
        stats[status]+=1
        words=None
        if status=="accepted":
            assert p and l
            sizes=historical.aligned_widths(r,audit)
            words=tuple(r[f] for f in FORMS)
            assert tuple(map(len,words))==sizes
            stats[r["class"]]+=1
        else:
            assert status=="excluded" and r["reason"]
        if p and l:
            rows[p][l].append((rid,words))
        else:
            missing[status]+=1
    if not owned:
        assert dict(stats)==historical.EXPECTED
    assert sum(len(v) for p in rows.values() for v in p.values())+sum(missing.values())==len(seen)
    return rows,dict(counts=dict(stats),unassigned=dict(missing),
                     page_sha256={p:by.digest().hex() for p,by in sorted(bypage.items())})


def new_slot(locus,index,word,r):
    split=ref.full.halves(word)
    return ref.half.Slot(locus,index,*split,(len(word),r,split[0][-1:]+split[1][:1]))


def project(rows,owned):
    all_pages,dispositions={},{}
    for p,lines in rows.items():
        segments=[[],[]]
        original,eligible,dig=Counter(),Counter(),sha256()
        for number,(locus,records) in enumerate(lines.items()):
            ids,forms=zip(*records,strict=True)
            original[number%2]+=1
            reason="EXCLUDED_RECORD" if None in forms else "SHORT" if len(forms)<4 else "ELIGIBLE"
            dig.update(encode([locus,number,ids,reason]))
            if reason!="ELIGIBLE":
                eligible[reason]+=1
                continue
            parity=number%2
            eligible["PARITY_"+str(parity)]+=1
            for i,words in enumerate(forms):
                role=0 if i==0 else 2 if i==len(forms)-1 else 1
                x,y=[new_slot(locus,i,w,role) for w in words]
                segments[parity].append((ids[i],x,y))
        has_both=min(eligible["PARITY_0"],eligible["PARITY_1"])>=2
        all_pages[p]=segments
        dispositions[p]=dict(original_parity=[original[0],original[1]],disposition=dict(eligible),
                             geometry_sha256=dig.hexdigest(),both_parities=has_both)
    if not owned:
        assert sum(sum(p["original_parity"]) for p in dispositions.values())==3929
        assert sum(p["disposition"].get("EXCLUDED_RECORD",0) for p in dispositions.values())==2240
        assert sum(p["disposition"].get(k,0) for p in dispositions.values() for k in ("PARITY_0","PARITY_1"))==1689
    return all_pages,dispositions


def counts_and_baseline(target,donors,fit,audit):
    cross={k:q for k,q in roles.role_counts(target,EXACT_GRAPH,audit).items() if k[0]!=k[1]}
    if not cross:
        return dict(opportunities=0,exact=0,iid=[0,0])
    laws=ref.local_profiles(donors,fit,{r for k in cross for r in k},audit)
    pack=bounds.enclosure(laws)
    terms=[0,0]
    for (r,s),values in cross.items():
        n=values[0]
        for j in (0,1):
            a,b=pack[r][j],pack[s][j]
            amount=sum(a[w]*b[w] for w in a) if not audit else sum(p*a[w] for w,p in b.items())
            terms[j]+=n*amount
    return dict(opportunities=sum(x[0] for x in cross.values()),exact=sum(x[1] for x in cross.values()),iid=terms)


def score_page(segments,fits,audit):
    known=[[r for r in a if all(x.word in f.familiar for x,f in zip(r[1:],fits,strict=True))]
           for a in segments]
    parts=[]
    for i,target in enumerate(known):
        forms=[counts_and_baseline([x[j+1] for x in target],[x[j+1] for x in known[1-i]],f,audit)
               for j,f in enumerate(fits)]
        n=forms[0]["opportunities"]
        assert n==forms[1]["opportunities"]
        parts.append(dict(pair_opportunities=n,familiar=len(target),
            changed=sum(x.word!=y.word for _,x,y in target),forms=dict(zip(FORMS,forms,strict=True)),
            aligned_sha256=sha256(encode([(rid,x.line,x.index,x.cell[1]) for rid,x,y in target])).hexdigest()))
    return parts


def group_gap(parts,form):
    rows=[p["forms"][form] for p in parts]
    n=sum(p["opportunities"] for p in rows)
    if not n:
        return None
    scale=F(1000,n)
    obs=sum(p["exact"] for p in rows)*scale
    cap=[2*sum(F(p["iid"][j],AREA) for p in rows)*scale for j in (0,1)]
    return dict(observed=obs,ceiling=cap,excess=[obs-x for x in reversed(cap)])


def evaluate(raw,audit,budget,checkpoint,owned):
    rows,lineage=lines_from(raw,audit,budget,owned)
    populations,geometry=project(rows,owned)
    groups={}
    fold_of={p:history.control.history_fold(p) for p in populations}
    for fold in sorted(set(fold_of.values())):
        fit_pages=[p for p in populations if fold_of[p]!=fold]
        assert all(fold_of[p]!=fold for p in fit_pages)
        fits=[ref.hidden.WidthFit([x[j+1] for p in fit_pages for part in populations[p] for x in part]) for j in (0,1)]
        for name in sorted(populations):
            if fold_of[name]!=fold:
                continue
            record=geometry[name]
            groups[name]=record|dict(fold=fold)
            if record["both_parities"]:
                groups[name]["parts"]=score_page(populations[name],fits,audit)
            checkpoint(dict(stage="HISTORICAL_ROLE_EQUALITY",page=name,fold=fold,
                            eligible=record["both_parities"]))
            budget()
    held={p:parts for p,x in groups.items()
          if (parts:=x.get("parts")) and sum(t["pair_opportunities"] for t in parts)}
    support=dict(pages=len(held),pairs=sum(a["pair_opportunities"] for x in held.values() for a in x),
                 changed_positions=sum(a["changed"] for x in held.values() for a in x),
                 changed_pages=sum(any(a["changed"] for a in x) for x in held.values()))
    support["passes"]=support["pages"]>=25 and support["pairs"]>=5000
    support["change_passes"]=support["changed_positions"]>=100 and support["changed_pages"]>=25
    result=dict(ledger=groups,lineage=lineage,support=support,protected_access=False,quanta=AREA)
    if not support["passes"]:
        return result|dict(outcome="UNASSESSABLE",paired="UNASSESSABLE")
    by_form={v:{p:group_gap(parts,v) for p,parts in held.items()} for v in FORMS}
    summary={}
    for j,v in enumerate(FORMS):
        data=by_form[v]
        stat=roles.statistic({p:x["excess"] for p,x in data.items()},1989000+100*j,audit,1)
        n=len(data)
        summary[v]=stat|dict(observed=float(sum(x["observed"] for x in data.values())/n),
             ceiling=[float(sum(x["ceiling"][i] for x in data.values())/n) for i in (0,1)])
    comparison={}
    paired="UNASSESSABLE"
    if support["change_passes"]:
        full={p:[b["excess"][0]-a["excess"][1],b["excess"][1]-a["excess"][0]]
              for p in held for a,b in [(by_form[FORMS[0]][p],by_form[FORMS[1]][p])]}
        comparison=roles.statistic(full,1989200,audit,1)
        paired=next((name for key,name in (("positive","INCREASE"),("negative","DECREASE"),("equivalent","EQUIVALENT"))
                     if comparison[key]),"OPEN")
    a,b=[summary[f]["positive"] for f in FORMS]
    return result|dict(outcome="BOTH_EXCEED" if a and b else "FAC_ONLY" if a else "DIPL_ONLY" if b else "OPEN",
                       forms=summary,paired=paired,comparison=comparison)


def fixture():
    rec=historical.historical.historical.previous.rec
    index=0
    for p in range(34):
        pid="held-historical-"+str(p)
        for j in range(12):
            if j==4:
                yield rec(index,pid,j,"",excluded=True)
                index+=1
                continue
            for k in range(12):
                word=("aaaa","bbbb","cccc","dddd")[p%4]
                yield rec(index,pid,j,word,"ee" if k%4==0 else None)
                index+=1


def qualify():
    synth=b"".join(map(encode,fixture()))
    parsed,trial=lines_from(synth,False,lambda:None,True)
    other,trial2=lines_from(synth,True,lambda:None,True)
    assert parsed==other and trial==trial2
    pop,desc=project(parsed,True)
    for name,x in pop.items():
        assert desc[name]["disposition"]==dict(PARITY_0=5,PARITY_1=6,EXCLUDED_RECORD=1)
        assert all(len(p)==n*12 for p,n in zip(x,(5,6),strict=True))
        assert desc[name]["both_parities"]


def run_once(path,digest,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<600
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(path=path,sha256=digest,
                       role="DERIVED_E013_PAIRED_HISTORICAL"))
            consumed.append(path)
            raw=history.historical.historical.read(path,digest)
            result=evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",
            dict(freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
                 remaining_passes_retired=True,elapsed=time.monotonic()-start))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        p=out+"/invented_historical.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt=run_once(p,base.sha(p),out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result['support']['passes'] and result['support']['change_passes']
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["paired marker projection","original sequence parity before exclusions",
                "common historical familiar-role projection","both complete invented paths"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,"--audit" in sys.argv,freeze)))


if __name__=="__main__":
    main()
