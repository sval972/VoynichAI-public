"""Forecast held documented expansion assignments from neighboring written signs."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
from itertools import combinations
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1265 as lineage, E2050 as site, E2053 as native

known, previous = site.known, site.previous
base, page, encode = site.base, site.page, site.encode
SOURCE = lineage.SOURCES
INPUTS = tuple(SOURCE)
OUT = "results/E2065"
REG = "data/metadata/E2065_registration.json"
PROTOCOL = "experiments/E2065_HELD_EXPANSION_CONTEXT_PROTOCOL.md"
CODE = "tools/E2065.py"
HARD_SECONDS = 240
ALPHA = 16
GRID = 10**30
MARGIN = F(1,100)
MODELS = ("LAYOUT","LEFT","RIGHT","BOTH")
CONTRASTS = (("BOTH_LAYOUT",3,0),("LEFT_LAYOUT",1,0),("RIGHT_LAYOUT",2,0),
             ("BOTH_LEFT",3,1),("BOTH_RIGHT",3,2))


def contexts(projected):
    groups=defaultdict(list)
    for row in projected:
        p=row["page"]
        fac,dipl=[tuple(map("".join,row["forms"][k])) for k in ("facs","dipl")]
        n=len(fac)
        for j in range(1,n-1):
            if fac[j]==dipl[j]:
                continue
            left,right=fac[j-1],fac[j+1]
            layout=(int(j>1),int(j+1==n-1),len(left),len(right))
            groups[row["fold"]].append((p,row["ids"][j],fac[j],dipl[j],layout,left[-1],right[0]))
    return groups


class ContextFit:
    def __init__(self, rows):
        self.types=defaultdict(Counter)
        self.layout=defaultdict(Counter)
        self.features=[defaultdict(Counter),defaultdict(Counter)]
        self.conditional=[defaultdict(Counter),defaultdict(Counter)]
        self.pooled=[Counter(),Counter()]
        for _,_,form,label,layout,left,right in rows:
            self.types[form][label]+=1
            self.layout[form,layout][label]+=1
            for i,s in enumerate((left,right)):
                width=layout[i+2]
                self.features[i][form,width][s]+=1
                self.conditional[i][form,width,label][s]+=1
                self.pooled[i][s]+=1
        for table in self.pooled:
            table[""]=0

    def weight(self, row,label):
        _,_,form,_,layout,left,right=row
        counts=self.types[form]
        w=self.layout[form,layout][label]+ALPHA*F(counts[label],counts.total())
        lr=[]
        for i,s in enumerate((left,right)):
            if s not in self.pooled[i]:
                s=""
            pool=self.pooled[i]
            background=F(pool[s]+1,pool.total()+len(pool))
            base=self.features[i][form,layout[i+2]]
            prior=(base[s]+ALPHA*background)/(base.total()+ALPHA)
            subset=self.conditional[i][form,layout[i+2],label]
            lr.append((subset[s]+ALPHA*prior)/(subset.total()+ALPHA))
        a,b=lr
        return [w,w*a,w*b,w*a*b]

    def score(self,u,v,audit):
        direct=self.weight(u,u[3]),self.weight(v,v[3])
        cross=self.weight(u,v[3]),self.weight(v,u[3])
        probs=[]
        for a,b,c,d in zip(*direct,*cross,strict=True):
            p=1/(1+(c/a)*(d/b)) if audit else a*b/(a*b+c*d)
            probs.append(round(GRID*p))
        return probs


def by_fold(groups,audit,budget,checkpoint):
    records=defaultdict(list)
    accounting={}
    for f,held in sorted(groups.items()):
        others=[row for g,rows in sorted(groups.items()) if g!=f for row in rows]
        model=ContextFit(others)
        cells=defaultdict(list)
        for row in held:
            cells[row[2],row[4][:2]].append(row)
        dropped=Counter(held_windows=len(held),fit_windows=len(others))
        fits=sorted({r[0] for r in others})
        test=sorted({r[0] for r in held})
        assert not (set(fits)&set(test))
        for (form,_),rows in sorted(cells.items()):
            if len({u[3] for u in rows})<2:
                dropped["single_expansion_cells"]+=1
                continue
            form_id=sha256(form.encode()).hexdigest()
            if audit:
                # Pair distinct label lists, then restore recorded order.
                by_label=defaultdict(list)
                for i,r in enumerate(rows):
                    by_label[r[3]].append(i)
                pair_indices=sorted(tuple(sorted((i,j))) for a,b in combinations(by_label.values(),2)
                                    for i in a for j in b)
            else:
                pair_indices=[(i,j) for i,j in combinations(range(len(rows)),2) if rows[i][3]!=rows[j][3]]
            for i,j in pair_indices:
                u,v=rows[i],rows[j]
                dropped["different_label_pairs"]+=1
                if u[0]==v[0]:
                    dropped["same_page_pairs"]+=1
                    continue
                if any(not model.types[form][r[3]] for r in (u,v)):
                    dropped["unseen_label_pairs"]+=1
                    continue
                probs=model.score(u,v,audit)
                tag=sha256(encode([u[1],v[1]])).hexdigest()
                records[form_id].append([tag,u[0],v[0],probs])
                dropped["scored_pairs"]+=1
            budget()
        assert dropped["different_label_pairs"]==sum(dropped[k]
                    for k in ("same_page_pairs","unseen_label_pairs","scored_pairs"))
        accounting[str(f)]=dict(fit_pages=fits,held_pages=test,counts=dict(sorted(dropped.items())))
        checkpoint(dict(stage="FOLD_COMPLETE",fold=f,scored=dropped["scored_pairs"],
                        contexts=len(held),fitted=len(others)))
    return dict(records),accounting


def ground(rows,left,right):
    return fsum(log2(r[3][left]/r[3][right]) for r in rows)/len(rows)


def page_deletion(records,events,left,right):
    reduced={}
    for p in sorted(events):
        remaining=[]
        for rows in records.values():
            used=[r for r in rows if p not in r[1:3]]
            if used:
                remaining.append(ground(used,left,right))
        if remaining:
            reduced[p]=fsum(remaining)/len(remaining)
    return reduced


def assessment(records,audit):
    counts=sum(map(len,records.values()))
    pages={p for rows in records.values() for r in rows for p in r[1:3]}
    common=dict(pairs=counts,types=len(records),pages=len(pages))
    contrasts={}
    for i,(name,left,right) in enumerate(CONTRASTS):
        changed={k:[r for r in rows if r[3][left]!=r[3][right]] for k,rows in records.items()}
        events={p for rows in changed.values() for r in rows for p in r[1:3]}
        response=sum(map(len,changed.values()))
        ntypes=sum(bool(x) for x in changed.values())
        ok=counts>=50 and len(pages)>=15 and len(records)>=6 and response>=25 and ntypes>=4 and len(events)>=10
        q=contrasts[name]=dict(status="UNASSESSABLE",support=common|
                               dict(changed=response,changed_types=ntypes,changed_pages=len(events),passes=ok))
        if ok:
            samples={k:native.pack(F(ground(rows,left,right))) for k,rows in records.items()}
            effect=previous.roles.statistic(samples,2065000+i,audit,MARGIN)
            outcome=previous.edits.decision(effect)
            by_page=page_deletion(records,pages,left,right)
            if len(by_page)!=len(pages):
                q["reason"]="one page deletion leaves no scored pair"
                continue
            bounds=[min(by_page.values()),max(by_page.values())]
            margin=float(MARGIN)
            guard=10**-12
            allowed={"POSITIVE":bounds[0]>margin+guard,"NEGATIVE":bounds[1]<-margin-guard,
                     "EQUIVALENT":max(map(abs,bounds))<margin-guard,"OPEN":True}
            q.update(effect=effect,status=outcome if allowed[outcome] else "OPEN",page_deletions=bounds)
    mean_scores={}
    if records:
        for i,mode in enumerate(MODELS):
            mean_scores[mode]=fsum(fsum(log2(r[3][i]/GRID) for r in rows)/len(rows)
                                   for rows in records.values())/len(records)
    return dict(contrasts=contrasts,mean_log_scores=mean_scores,support=common)


def evaluate(raw,run_bytes,audit,budget,checkpoint,owned):
    projected, source=lineage.paired_runs(BytesIO(raw),BytesIO(run_bytes),audit,budget,not owned)
    groups=contexts(projected)
    windows=sum(map(len,groups.values()))
    checkpoint(dict(stage="ORIGINAL_RUN_JOIN",runs=len(projected),pages=source["original_pages"],
                    candidates=windows,counts=source["statuses"]))
    records,binding=by_fold(groups,audit,budget,checkpoint)
    panel=assessment(records,audit)
    return dict(outcome=panel["contrasts"]["BOTH_LAYOUT"]["status"],panel=panel,
                context_windows=windows,runs=len(projected),source_counts=source["statuses"],
                binding=binding,ledger=records,protected_access=False)


def fixture():
    rows,runs=[],[]
    for p in range(36):
        event=f"owned-page-{p:02d}"
        crossed=p%2
        for suffix in "cdefghij":
            for _ in range(2):
                line=f"{event}:line{len(runs)}"
                i=len(rows)
                left=previous.plain(event,line,i,"ux" if crossed else "uy")
                middle=known.prior.example(event,line,i+1,["a",suffix],
                                           [("b","st" if crossed else "mn")])
                right=previous.plain(event,line,i+2,"zz" if crossed else "ww")
                block=[left,middle,right]
                rows.extend(block)
                runs.append(dict(run_id=f"run{len(runs)}",record_ids=[r["record_id"] for r in block],
                                 page_event_path=event,line_event_path=line))
    return rows,runs


def qualify():
    u=("p","r1","ab","axb",(0,1,2,2),"x","k")
    v=("q","r2","ab","ayb",(0,1,2,2),"y","l")
    law=ContextFit([u]*20+[v]*20)
    a=law.score(u,v,False)
    assert a==law.score(u,v,True) and a[0]==GRID//2 and a[0]<a[1]==a[2]<a[3]
    reverse=(u[:3]+(v[3],)+u[4:],v[:3]+(u[3],)+v[4:])
    b=law.score(*reverse,True)
    assert all(x+y==GRID for x,y in zip(a,b,strict=True))
    assert assessment({},True)["contrasts"]["BOTH_LAYOUT"]["status"]=="UNASSESSABLE"
    known=law.score(u,v,False)
    no_context=u[:5]+("!", "!")
    other_context=v[:5]+("!", "!")
    assert known[-1]>law.score(no_context,other_context,False)[-1]==GRID//2


def verify_producer_receipt(out, freeze, expected):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"]==freeze and receipt["status"]=="COMPLETE"
    assert receipt["sources_consumed"]==list(expected)
    assert not (ROOT / out / "producer_original_failure.json").exists()


def run_once(sources, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))

    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        if peak>=764*1024**2 or time.monotonic()-start>=HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()
            arrays=[]
            for path,digest in sources.items():
                base.write(f"{out}/{phase}_source_{len(consumed)}.json",dict(path=path,sha256=digest,
                    role="OWNED_INVENTED" if owned else "DERIVED_E013_PAIRED_ONLY"))
                consumed.append(path)
                arrays.append(previous.archive.read(path,digest))
            result=evaluate(*arrays,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        arrays = fixture()
        chosen = [f"{out}/{stem}.jsonl.gz" for stem in ("invented-aligned","invented-runs")]
        for path,rows in zip(chosen,arrays,strict=True):
            with gzip.open(ROOT/path,"xb") as f:
                for row in rows:
                    f.write(encode(row))
        sources = {p:base.sha(p) for p in chosen}
        run_once(sources,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,chosen)
        receipt=run_once(sources,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["outcome"]=="POSITIVE" and result["panel"]["support"]["types"]==8
        assert all(x["status"]=="POSITIVE" for x in result["panel"]["contrasts"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(
            error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["paired original runs and exact off-fold type/label support",
            "normalized reversal, unknown context refusal and layout baseline equality",
            "end-to-end recovery of different expansion choices from both sign cues"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    freeze = sys.argv[sys.argv.index("--freeze-commit")+1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,INPUTS)
    receipt = run_once(SOURCE,OUT,audit,freeze)
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
