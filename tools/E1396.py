"""Measure joint flank recurrence with fixed one-sided spellings."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, permutations
import json
from math import comb
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base, E1194 as archive

OUT = "results/E1396"
REG = "data/metadata/E1396_registration.json"


def earliest(rows,audit):
    if audit:
        selected = {}
        for row in rows:
            if row[0] not in selected or row[1]<selected[row[0]][1]:
                selected[row[0]] = row
        retained = sorted(selected.values())
    else:
        retained = []
        previous = None
        for row in sorted(rows):
            if row[0]!=previous:
                retained.append(row)
                previous = row[0]
    identities = {r[:2] for r in retained}
    dropped = sorted(r for r in rows if r[:2] not in identities)
    assert len(retained)+len(dropped)==len(rows) and len(retained)==len({r[0] for r in rows})
    return retained,dropped


def collisions(values):
    return sum(comb(n,2) for n in Counter(values).values())


def margins(rows,audit):
    m = comb(len(rows),2)
    if audit:
        left = sum(a[2]==b[2] for a,b in combinations(rows,2))
        right = sum(a[3]==b[3] for a,b in combinations(rows,2))
    else:
        left = collisions(r[2] for r in rows)
        right = collisions(r[3] for r in rows)
    assert 0<=left<=m and 0<=right<=m
    return m,left,right,F(left*right,m) if m else F()


def joint(rows,audit):
    if audit:
        return sum(a[2:]==b[2:] for a,b in combinations(rows,2))
    return collisions(r[2:] for r in rows)


def prepare(frame,audit):
    cells = defaultdict(list)
    lines = []
    for row in frame:
        words = row["line"].split(" ")
        identity = {k:row[k] for k in ("source_index","locus","group","page","fold")}
        lines.append(identity | {"words":len(words)})
        for i in range(1,len(words)-1):
            l,m,r = words[i-1:i+2]
            key = (row["group"],m,len(l),len(r),i==1,i==len(words)-2)
            cells[key].append((row["source_index"],i,l,r))
    ledgers,score_cells = [],[]
    for ordinal,(key,rows) in enumerate(sorted(cells.items())):
        group,_,a,b,first,last = key
        retained,dropped = earliest(rows,audit)
        m,left,right,expected = margins(retained,audit)
        entry = dict(ordinal=ordinal,group=group,lengths=[a,b],left_first=first,right_last=last,
                     retained=[list(r[:2]) for r in retained],omitted=[list(r[:2]) for r in dropped],
                     pairs=m,left=left,right=right,expected=str(expected),informative=0<left<m and 0<right<m)
        ledgers.append(entry)
        if entry["informative"]:
            score_cells.append((entry,retained))
    assert sum(len(r) for r in cells.values())==sum(r["words"]-2 for r in lines)
    expected = sum((F(r["expected"]) for r,_ in score_cells),F())
    groups = len({r["group"] for r,_ in score_cells})
    pairs = sum(r["pairs"] for r,_ in score_cells)
    support = dict(cells=len(cells),informative_cells=len(score_cells),groups=groups,pairs=pairs,expected=str(expected),
                   omitted=sum(len(r["omitted"]) for r in ledgers),
                   passes=len(score_cells)>=12 and groups>=10 and pairs>=60 and expected>=3)
    return dict(support=support,lines=lines,ledgers=ledgers),score_cells


def score(prepared,audit,seed):
    record,cells = prepared
    groups = defaultdict(lambda:[0,0,F()])
    for entry,rows in cells:
        value = joint(rows,audit)
        assert max(0,entry["left"]+entry["right"]-entry["pairs"])<=value<=min(entry["left"],entry["right"])
        entry["joint"] = value
        totals = groups[entry["group"]]
        totals[0] += entry["pairs"]
        totals[1] += value
        totals[2] += F(entry["expected"])
    assert sum(x[0] for x in groups.values())==record["support"]["pairs"]
    assert sum((x[2] for x in groups.values()),F())==F(record["support"]["expected"])
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary = sampler([dict(group=g,glyphs=n,gain_bits=float(1000*(actual-expected)))
                       for g,(n,actual,expected) in sorted(groups.items())],seed)["summary"]
    return record | dict(summary=summary,group_totals={g:[n,a,str(e)] for g,(n,a,e) in groups.items()},
                         observed=sum(a for _,a,_ in groups.values()))


def evaluate(read,audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        base.validate_frame(frame,split,folds,base.ALPHABET)
        prepared[v] = prepare(frame,audit)
    if not all(p[0]["support"]["passes"] for p in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:p[0] for v,p in prepared.items()})
    views = {v:score(p,audit,1396000+i) for i,(v,p) in enumerate(prepared.items())}
    values = [d["summary"] for d in views.values()]
    outcome = "UNRESOLVED"
    if all(s["mean"]>5 and s["low"]>0 for s in values):
        outcome = "JOINT_EXCESS"
    elif all(s["mean"]<-5 and s["high"]<0 for s in values):
        outcome = "JOINT_DEFICIT"
    elif all(s["low"]>=-5 and s["high"]<=5 for s in values):
        outcome = "SMALL_RESIDUAL"
    return dict(outcome=outcome,views=views)


def selfcheck(audit):
    sample = [(0,2,"a","c"),(1,3,"a","c"),(2,1,"b","d"),(3,1,"b","d")]
    assert margins(sample,audit)==(6,2,2,F(2,3)) and joint(sample,audit)==2
    outcomes = [joint([(sid,i,l,r) for (sid,i,l,_),r in zip(sample,p,strict=True)],audit)
                for p in permutations(r[3] for r in sample)]
    assert F(sum(outcomes),len(outcomes))==F(2,3)
    retained,dropped = earliest(sample+[(1,1,"z","z")],audit)
    assert retained[1]==(1,1,"z","z") and dropped==[(1,3,"a","c")]
    assert margins(sample[:1],audit)==(0,0,0,F()) and margins(sample[:2],audit)==(1,1,1,F(1))


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed==base.SOURCES and all(base.sha(p)==h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: exact labeled permutations and earliest-per-line selection passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start,consumed = time.monotonic(),[]
    cap = 4*1024**2
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start<90
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path,allowed[path],cap=cap))

            result = evaluate(read,audit)
        assert set(consumed)==set(allowed) and time.monotonic()-start<90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"joint flank recurrence")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<cap
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       views={v:{k:d[k] for k in ("support","summary","observed") if k in d} for v,d in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
