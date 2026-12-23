"""Measure what marked expansions change in a held line-onset comparison."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1981 as historical, E1940 as invented, E2023 as onset

base,page,encode=historical.base,historical.page,historical.encode
history=historical.history
SOURCE=historical.SOURCE
OUT="results/E2024"
REG="data/metadata/E2024_registration.json"
PROTOCOL="experiments/E2024_HISTORICAL_ONSET_REMAINDER_PROTOCOL.md"
CODE="tools/E2024.py"
FORMS=("ABBREVIATED","EXPANDED")
REGIONS=onset.REGIONS


def source_lines(raw,audit,budget,owned):
    collected=defaultdict(lambda:defaultdict(list))
    source=Counter()
    unassigned=Counter()
    earlier=-1
    ids=set()
    for i,b in enumerate(raw.splitlines()):
        if i%128==0:
            budget()
        row=json.loads(b)
        start,rid=row["byte_start"],row["record_id"]
        assert start>earlier and rid not in ids
        earlier=start
        ids.add(rid)
        p,l=row["page_event_path"],row["line_event_path"]
        role=row["status"]
        source[role]+=1
        if role=="accepted":
            assert p and l
            historical.aligned_widths(row,audit)
            pair=(tuple(row["facs"]),tuple(row["dipl"]))
            source[row["class"]]+=1
        else:
            assert role=="excluded" and row["reason"]
            pair=None
        if p and l:
            collected[p][l].append((rid,pair))
        else:
            unassigned[role]+=1
    if not owned:
        assert dict(source)==historical.EXPECTED
    assert sum(len(line) for pages in collected.values() for line in pages.values())+unassigned.total()==len(ids)
    return collected,dict(source=dict(source),unassigned=dict(unassigned))


def project(lines,budget,checkpoint,owned):
    roster={}
    info={}
    for p,rows in sorted(lines.items()):
        fold=history.control.history_fold(p)
        counts=Counter()
        for l,records in rows.items():
            rid,joined=zip(*records,strict=True)
            if any(r is None for r in joined):
                counts["HAS_EXCLUDED_RECORD"]+=1
                continue
            if len(records)<4:
                counts["SHORT_LINE"]+=1
                continue
            counts["COMPLETE_ARCHIVE_LINE"]+=1
            a,b=zip(*joined,strict=True)
            indexes,width=onset.matched_indices(a,b)
            if indexes is None:
                counts["START_SHORT" if min(width)<3 else "BODY_WIDTH_MISS"]+=1
                continue
            changed=sum(a[j]!=b[j] for j in indexes)
            forms={}
            for form,words in zip(FORMS,(a,b),strict=True):
                forms[form]={r:tuple(words[i][:2] if r=="PREFIX" else words[i][2:] for i in indexes)
                             for r in REGIONS}
            line_id=sha256(encode([p,l])).hexdigest()
            assert line_id not in roster
            roster[line_id]=dict(group=p,line=l,fold=fold,width=width,indexes=indexes,
                                  original_count=len(records),changed=changed,forms=forms,
                                  records_sha=sha256(encode([rid[j] for j in indexes])).hexdigest())
            counts["MATCHED_START"]+=1
            counts["CHANGED_MATCHED_START"]+=int(changed>0)
        info[p]=dict(dispositions=dict(counts),original_lines=len(rows))
        checkpoint(dict(stage="PAIRED_LINE_ADMISSION",page=p,lines=len(rows),matches=counts["MATCHED_START"]))
        budget()
    if not owned:
        assert sum(s["original_lines"] for s in info.values())==3929
        assert sum(s["dispositions"].get("COMPLETE_ARCHIVE_LINE",0) for s in info.values())==1689
    return roster,info


def held(roster,audit,budget,checkpoint):
    output={f:{r:{} for r in REGIONS} for f in FORMS}
    coverage={}
    for fold in sorted({r["fold"] for r in roster.values()}):
        fit=[r for r in roster.values() if r["fold"]!=fold]
        held={k:r for k,r in roster.items() if r["fold"]==fold}
        assert not ({x["group"] for x in fit}&{x["group"] for x in held.values()})
        coverage[str(fold)]=dict(target=len(held),fit=len(fit))
        for name in FORMS:
            for region in REGIONS:
                stock=onset.fit_roles(fit,name,region)
                dest=output[name][region]
                for k,r in held.items():
                    observed=r["forms"][name][region]
                    counts=stock.get(r["width"],[Counter(),Counter()])
                    p=onset.predict(counts,observed,audit)
                    assert len(p)==len(r["indexes"])-1 and all(0<t<1 for t in p)
                    dest[k]=dict(probs=list(map(str,p)),
                        no_fit=r["width"] not in stock,
                        unseen=sum(w not in counts[0] and w not in counts[1] for w in observed))
        checkpoint(dict(stage="HELD_ROLE_FORECAST",fold=fold,fit=len(fit),target=len(held)))
        budget()
    return output,coverage


def group_scores(records,roster):
    agg=defaultdict(list)
    for k,p in records.items():
        z=[log2(float(2*F(v))) for v in p["probs"]]
        agg[roster[k]["group"]].append(fsum(z)/len(z))
    return {g:fsum(z)/len(z) for g,z in agg.items()}


def evaluate(raw,audit,budget,checkpoint,owned):
    lines,identity=source_lines(raw,audit,budget,owned)
    roster,index=project(lines,budget,checkpoint,owned)
    support=dict(lines=len(roster),pages=len({r["group"] for r in roster.values()}),
                 changed_lines=sum(r["changed"]>0 for r in roster.values()),
                 changed_pages=len({r["group"] for r in roster.values() if r["changed"]}),
                 comparisons=sum(len(r["indexes"])-1 for r in roster.values()))
    support["passes"]=support["lines"]>=100 and support["pages"]>=25
    support["expansion_passes"]=support["passes"] and support["changed_lines"]>=100 and support["changed_pages"]>=25
    metadata={k:{f:v for f,v in r.items() if f!="forms"} for k,r in roster.items()}
    out=dict(outcome="UNASSESSABLE",support=support,identity=identity,pages=index,roster=metadata,protected_access=False)
    if not support["passes"]:
        return out
    probs,coverage=held(roster,audit,budget,checkpoint)
    groups={name:{seg:group_scores(probs[name][seg],roster) for seg in REGIONS}
            for name in FORMS}
    values={f:{r:onset.inference.interval(groups[f][r],2024010+2*i+j,audit,.02)
               for j,r in enumerate(REGIONS)} for i,f in enumerate(FORMS)}
    out.update(probs=probs,coverage=coverage,scores=values,group_scores=groups)
    if support["expansion_passes"]:
        a,b=FORMS
        shift={r:{g:groups[b][r][g]-s for g,s in groups[a][r].items()} for r in REGIONS}
        compare={r:onset.inference.interval(y,2024000+i,audit,.02)
                 for i,(r,y) in enumerate((("REMAINDER",shift["REMAINDER"]),("PREFIX",shift["PREFIX"])))}
        e=compare["REMAINDER"]
        decision=next((name for key,name in (("positive","EXPANDED_STRONGER"),("negative","EXPANDED_WEAKER"),
                                             ("equivalent","EQUIVALENT")) if e[key]),"OPEN")
        out.update(outcome=decision,changes=compare)
    return out


def fixture():
    n=0
    for g in range(40):
        p=f"owned-p-{g}"
        for row in range(4):
            yield invented.rec(n,p,row,"aaxxx","y")
            n+=1
            for _ in range(4):
                yield invented.rec(n,p,row,"bbxxx")
                n+=1
        yield invented.rec(n,p,6,"",excluded=True)
        n+=1


def qualify():
    records=[("aaxxx","aaxxy"),("baaaa","bzz"),("bbxxx","bbxxx"),("bbxxx","bbxxx")]
    a,b=zip(*records)
    row,width=onset.matched_indices(a,b)
    assert row==[0,2] and width==(5,5)
    for audit in (False,True):
        rows,ident=source_lines(b"".join(map(encode,fixture())),audit,lambda:None,True)
        roster,_=project(rows,lambda:None,lambda _:None,True)
        assert len(roster)==160 and ident["source"]["marked_changed"]==160
        assert all(x["changed"]==1 and len(x["indexes"])==4 for x in roster.values())

def run_once(path,digest,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<240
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
        assert result['outcome']=='EXPANDED_STRONGER'
        assert result['changes']['PREFIX']['equivalent'] and result['support']['changed_lines']==160
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["paired marker projection and line admission","matched original paired widths",
                "known expansion changes remainder only","both complete invented paths"]))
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
