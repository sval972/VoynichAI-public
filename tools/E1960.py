"""Compare separate-line spelling information in paired historical forms."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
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
from tools import E1940 as previous
from tools import E1938 as pairing

history,half = previous.history,previous.half
base,page,encode = previous.base,previous.page,previous.encode
SOURCE=previous.SOURCE
FORMS,ORIENTATIONS=previous.FORMS,previous.ORIENTATIONS
OUT="results/E1960"
REG="data/metadata/E1960_registration.json"
PROTOCOL="experiments/E1960_HISTORICAL_PAGE_PREFERENCES_PROTOCOL.md"
CODE="tools/E1960.py"
MODELS=("JOIN","OTHER_PAGE","SAME_PAGE")
MASS=20


def fragments(word,orientation):
    a,b=half.half.split(word)
    assert a and b
    return (a,b) if orientation=="HEAD_FIXED" else (b,a)


class HistoricalJoin:
    def __init__(self,words,orientation,audit):
        self.orientation=orientation
        self.audit=audit
        self.words=set(words)
        self.alphabet=frozenset(c for w in words for c in w)
        self.inventory=defaultdict(Counter)
        self.fixed=defaultdict(Counter)
        self.marginal=defaultdict(Counter)
        self.joint=defaultdict(Counter)
        for word in words:
            w=len(word)
            a,b=fragments(word,orientation)
            u=pairing.bridge.fixed_sign(a,orientation)
            v=pairing.bridge.moving_sign(b,orientation)
            self.inventory[w][b]+=1
            self.fixed[w,a][b]+=1
            self.marginal[w][v]+=1
            self.joint[w,u][v]+=1

    @cache
    def known_probabilities(self,w,a):
        signs=len(self.alphabet)
        part_inventory=self.inventory[w]
        denominator=part_inventory.total()+1
        power=signs**(w-len(a))
        u=pairing.bridge.fixed_sign(a,self.orientation)
        weights={}
        for b in sorted(self.fixed[w,a]):
            v=pairing.bridge.moving_sign(b,self.orientation)
            prior=Fraction(signs*self.marginal[w][v]+1,signs*denominator)
            if self.audit:
                join=(MASS*prior+self.joint[w,u][v])/prior
            else:
                join=MASS+Fraction(self.joint[w,u][v],prior)
            weights[b]=(part_inventory[b]*power+1)*join
        total=sum(weights.values())
        return {b:n/total for b,n in weights.items()}

    def probabilities(self,word,local):
        a,b=fragments(word,self.orientation)
        w=len(word)
        original=self.known_probabilities(w,a)
        control=self.fixed[w,a]
        source=local.get((w,a),Counter())
        m=source.total()
        mixing=Fraction(m,m+MASS)
        assert source.keys()<=control.keys()==original.keys()
        probabilities=[original[b]]
        active=False
        if m:
            active=any(source[t]*control.total()!=n*m for t,n in control.items())
        for row in (control,source):
            p=(1-mixing)*original[b]+mixing*Fraction(row[b],max(1,row.total()))
            probabilities.append(p)
        assert all(0<p<=1 for p in probabilities)
        return probabilities,active


def source_frame(data,budget):
    pages=defaultdict(list)
    index=defaultdict(dict)
    folds={}
    for row in data:
        budget()
        page=row["page"]
        line=row["locus"]
        assert row["group"]==page and folds.setdefault(page,row["fold"])==row["fold"]
        ordinal=index[page].setdefault(line,len(index[page]))
        pages[page].append((ordinal%2,row))
    return pages,index,folds


def held_page(records,laws,budget):
    # The paired editions use the same native lexical records and line assignment.
    known=[(i,r) for i,r in records if all(w in fit.words for w,fit in zip(r["words"],laws,strict=True))]
    parts=[]
    for i in (0,1):
        orig=[r for k,r in records if k==i]
        test=[r for k,r in known if k==i]
        donor=[r for k,r in known if k!=i]
        assert not {r["locus"] for r in test}&{r["locus"] for r in donor}
        paired=[]
        for j,fit in enumerate(laws):
            counts=defaultdict(Counter)
            for r in donor:
                w=r["words"][j]
                a,b=fragments(w,fit.orientation)
                counts[len(w),a][b]+=1
            logs=[[] for _ in MODELS]
            n=0
            for r in test:
                w=r["words"][j]
                predictions,active=fit.probabilities(w,counts)
                n+=active
                for terms,p in zip(logs,predictions,strict=True):
                    terms.append(log2(p))
            paired.append(dict(scores=[round(fsum(v),8) for v in logs],active=n))
        identities=[r["id"] for r in test]
        parts.append(dict(paired=paired,selected=len(orig),known=len(test),known_donors=len(donor),
            changed_known=sum(r["words"][0]!=r["words"][1] for r in test),
            id_sha256=sha256(encode(identities)).hexdigest(),
            line_ids=sorted({r["locus"] for r in orig})))
        budget()
    assert len({p["line_ids"][0] for p in parts})==2
    return dict(parts=parts,eligible_positions=len(records),joint_known=len(known))


def contrasts(ledger,seed,audit):
    known={p:row["joint_known"] for p,row in ledger.items() if row["joint_known"]}
    value={}
    paired_gains=[]
    for f,form in enumerate(FORMS):
        outcomes={}
        for k,(a,b) in enumerate(((2,1),(2,0),(1,0))):
            gain={p:fsum(s["paired"][f]["scores"][a]-s["paired"][f]["scores"][b]
                          for s in ledger[p]["parts"])/n for p,n in known.items()}
            label=MODELS[a]+"_OVER_"+MODELS[b]
            outcomes[label]=pairing.interval(gain,seed+5*f+k,audit,.02)
            if k==0:
                paired_gains.append(gain)
        value[form]=outcomes
    shift={p:paired_gains[0][p]-paired_gains[1][p] for p in known}
    return dict(forms=value,abbreviated_minus_expanded=pairing.interval(shift,seed+15,audit,.02),
                pages=len(known),joint_familiar=sum(known.values()))


def evaluate(raw,audit,budget,checkpoint,owned):
    rows,lineage=history.paired_history(raw,audit,budget,owned)
    pages,index,folds=source_frame(rows,budget)
    selected={}
    dispositions={}
    for name,records in sorted(pages.items()):
        geometry=[sum(i%2==k for i in index[name].values()) for k in (0,1)]
        disposition=dict(lines=geometry,paired_positions=len(records),eligible=min(geometry)>=2)
        if disposition["eligible"]:
            selected[name]=records
        dispositions[name]=disposition
    checkpoint(dict(stage="PAIRED_LINE_EVENT_FRAME",pages=len(selected),words=len(rows),
                    exclusions=len(dispositions)-len(selected)))
    panels={}
    for ori in ORIENTATIONS:
        ledger={}
        for f in sorted(set(folds.values())):
            in_fit=[r["words"] for r in rows if r["fold"]!=f]
            models=[HistoricalJoin(list(ws),ori,audit) for ws in zip(*in_fit,strict=True)]
            checkpoint(dict(orientation=ori,stage="OTHER_HISTORICAL_FOLDS",fold=f,slots=len(in_fit),
                            vocabularies=[len(x.words) for x in models]))
            for name,r in selected.items():
                if folds[name]==f:
                    ledger[name]=held_page(r,models,budget)
                    checkpoint(dict(orientation=ori,stage="HELD_PAIRED_HISTORICAL_PAGE",page=name,
                                    paired=ledger[name]["joint_known"]))
            HistoricalJoin.known_probabilities.cache_clear()
        support={}
        for i,f in enumerate(FORMS):
            active={p:sum(q["paired"][i]["active"] for q in s["parts"]) for p,s in ledger.items()}
            n,g=sum(active.values()),sum(k>0 for k in active.values())
            support[f]=dict(slots=n,pages=g,passes=n>=200 and g>=25)
        panels[ori]=dict(ledger=ledger,support=support)
    prefix="HISTORICAL_PAGE_PREFERENCES_"
    result=dict(lineage=lineage,dispositions=dispositions,views=panels,source_policy="DERIVED_E013_PAIRED_ONLY")
    if not all(k["passes"] for o in panels.values() for k in o["support"].values()):
        return result | dict(outcome=prefix+"UNASSESSABLE")
    gains,shift=[],[]
    for i,ori in enumerate(ORIENTATIONS):
        comp=contrasts(panels[ori]["ledger"],1960000+100*i,audit)
        panels[ori]["comparison"]=comp
        gains.extend(all(z[label]["positive"] for label in ("SAME_PAGE_OVER_OTHER_PAGE","SAME_PAGE_OVER_JOIN"))
                     for z in comp["forms"].values())
        shift.append(comp["abbreviated_minus_expanded"])
    verdict="ABBREVIATED_LARGER" if all(x["positive"] for x in shift) else (
            "EXPANDED_LARGER" if all(x["negative"] for x in shift) else (
            "STABLE_LOCAL_GAIN" if all(gains) and all(x["equivalent"] for x in shift) else "OPEN"))
    return result | dict(outcome=prefix+verdict)


def qualify():
    previous.qualify()
    for audit in (False,True):
        for ori in ORIENTATIONS:
            words=["aabaaa","aabaab","aabaab","babaaa","babaab"]
            fit=HistoricalJoin(words,ori,audit)
            first="aabaab"
            a,b=fragments(first,ori)
            p=fit.known_probabilities(len(first),a)
            assert p.keys()==fit.fixed[len(first),a].keys()
            assert sum(p.values())==1 and len(p)>1
            donor={(len(first),a):Counter({b:30})}
            values,active=fit.probabilities(first,donor)
            assert active and values[2]>values[1] and values[2]>values[0]


def fixture():
    n=0
    heads=("aab","bab","cab")
    tails=("aaa","aab","aac")
    for i in range(65):
        name="owned-historical-page-"+str(i)
        shift=i%len(heads)
        for line in range(8):
            for j in range(19):
                index=(j+line)%len(heads)
                word=heads[index]+tails[(index+shift)%len(tails)]
                yield previous.rec(n,name,line,word,word[-1]+"e")
                n+=1


def run_once(path,digest,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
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
        assert all(q["passes"] for panel in result["views"].values() for q in panel["support"].values())
        assert all(x["SAME_PAGE_OVER_OTHER_PAGE"]["positive"] for v in result["views"].values()
                   for x in v["comparison"]["forms"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["independent paired marker and role alignment","exact known-class grammar-free odds",
                "matched local donor mixtures and planted page preferences","both complete invented paths"]))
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
        print("PREFLIGHT_PASS")
        return
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,"--audit" in sys.argv,freeze)))


if __name__=="__main__":
    main()
