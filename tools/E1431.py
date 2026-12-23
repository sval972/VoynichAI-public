"""Test contextual identity transfer between standalone and wrapped gallows."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from heapq import nsmallest
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1411 as inputs, E1416 as common

base, archive = inputs.base, inputs.archive
OUT = "results/E1431"
REG = "data/metadata/E1431_registration.json"
CAP = inputs.CAP
GLYPHS = "fkpt"
FORMS = ("plain","wrapped")
ROLES = ("first","inner","last")
METRICS = ("cross_marginal","own_marginal","own_cross")


def glyph(unit):
    if len(unit) == 1 and unit in GLYPHS:
        return "plain",unit
    if len(unit) == 3 and unit[0] == "c" and unit[2] == "h" and unit[1] in GLYPHS:
        return "wrapped",unit[1]
    return None


def context(units,i):
    left = units[i-1] if i else "<START>"
    right = units[i+1] if i+1 < len(units) else "<END>"
    return tuple("G" if glyph(u) is not None else u for u in (left,right))


def prepare(frame,view,audit):
    events,records = [],[]
    for line in frame:
        row = {k:line[k] for k in ("source_index","locus","page","group","fold")}
        records.append(row)
        words = [base.segment(w,audit) for w in line["line"].split(" ")]
        excluded = [i for i,w in enumerate(words) if w is None]
        if excluded:
            row["excluded_words"] = excluded
            continue
        for w,units in enumerate(words):
            role = "first" if not w else "last" if w+1==len(words) else "inner"
            for i,u in enumerate(units):
                target = glyph(u)
                if target is None:
                    continue
                form,identity = target
                sid = row["source_index"]
                key = sha256(f"{view}:{sid}:{w}:{i}".encode()).digest(),sid,w,i
                events.append((row,w,i,form,role,context(units,i),identity,key))
                row.setdefault("targets",[]).append([w,i,form,role,GLYPHS.index(identity)])
    return dict(records=records,excluded_lines=sum("excluded_words" in r for r in records)),events


def marginal(counts,audit):
    den = 2*sum(counts.values())+len(GLYPHS)
    ratio = Fraction if audit else lambda a,b:a/b
    return [ratio(2*counts[g]+1,den) for g in GLYPHS]


def fits(events,audit):
    result = {}
    for fold in range(5):
        pool = defaultdict(list)
        for event in events:
            r,_,_,form,role,*_ = event
            if r["fold"] != fold:
                pool[form,role].append(event)
        table = {}
        for role in ROLES:
            n = min(len(pool[form,role]) for form in FORMS)
            for form in FORMS:
                rows = pool[form,role]
                def rank(e):
                    return e[-1]
                sample = nsmallest(n,rows,key=rank) if audit else sorted(rows,key=rank)[:n]
                cells = defaultdict(Counter)
                for *_,x,g,key in sample:
                    cells[x][g] += 1
                table[form,role] = dict(target=marginal(Counter(e[-2] for e in rows),audit),
                                         donor=marginal(Counter(e[-2] for e in sample),audit),cells=cells,n=n)
        result[fold] = table
    return result


def probabilities(target,donor,cell):
    counts = donor["cells"].get(cell,{})
    weights = [m*(counts.get(g,0)+8*p)/p for g,m,p in zip(GLYPHS,target,donor["donor"],strict=True)]
    total = sum(weights)
    return [w/total for w in weights]


def readiness(events,fitted):
    info = {}
    for form in FORMS:
        rows = [e for e in events if e[3] == form]
        covered = []
        for r,_,_,_,role,cell,_,_ in rows:
            table = fitted[r["fold"]]
            if all(sum(table[f,role]["cells"].get(cell,{}).values()) >= 3 for f in FORMS):
                covered.append(r)
        info[form] = dict(targets=len(rows),groups=len({r[0]["group"] for r in rows}),
                          covered=len(covered),covered_groups=len({r["group"] for r in covered}))
    passed = all(d["targets"] >= 100 and d["groups"] >= 15 and d["covered"] >= 50 and d["covered_groups"] >= 10
                 for d in info.values())
    return dict(forms=info,passes=passed)


def score(data,events,fitted,audit,seed):
    groups = {f:defaultdict(list) for f in FORMS}
    for r,w,i,form,role,cell,g,_ in events:
        other = FORMS[1-FORMS.index(form)]
        table = fitted[r["fold"]]
        target = table[form,role]["target"]
        index = GLYPHS.index(g)
        b = target[index]
        a = probabilities(target,table[form,role],cell)[index]
        x = probabilities(target,table[other,role],cell)[index]
        gains = [inputs.log_ratio(u,v,audit) for u,v in ((x,b),(a,b),(a,x))]
        r.setdefault("scores",[]).append([w,i,*gains])
        groups[form][r["group"]].append(gains)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for j,form in enumerate(FORMS):
        summaries[form] = {m:sampler([dict(group=g,glyphs=len(rows),gain_bits=common.group_total([v[i] for v in rows]))
                                      for g,rows in sorted(groups[form].items())],seed+j)["summary"]
                           for i,m in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def decision(stats):
    transfer = all(s["cross_marginal"]["mean"] > .01 and s["cross_marginal"]["low"] > 0 for s in stats)
    separate = all(s[m]["mean"] > .01 and s[m]["low"] > 0 for s in stats for m in ("own_cross","own_marginal"))
    return dict(transfer=transfer,form_specific=separate)


def evaluate(read,audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(inputs.corpus.frame_path(v))
        base.validate_frame(frame,split,folds,base.ALPHABET)
        data,events = prepare(frame,v,audit)
        fitted = fits(events,audit)
        data["support"] = readiness(events,fitted)
        data["matched_fit_counts"] = {str(f):{role:table["plain",role]["n"] for role in ROLES}
                                      for f,table in fitted.items()}
        prepared[v] = data,events,fitted
    if not all(p[0]["support"]["passes"] for p in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:p[0] for v,p in prepared.items()})
    views = {v:score(*p,audit,1431000+2*i) for i,(v,p) in enumerate(prepared.items())}
    flags = decision([s for d in views.values() for s in d["summaries"].values()])
    outcome = "TRANSFER_AND_FORM_SPECIFIC" if all(flags.values()) else (
              "TRANSFER_GAIN" if flags["transfer"] else "FORM_SPECIFIC" if flags["form_specific"] else "UNRESOLVED")
    return dict(outcome=outcome,decisions=flags,views=views)


def selfcheck(audit):
    assert glyph("k") == ("plain","k") and glyph("ckh") == ("wrapped","k") and glyph("ch") is None
    assert context(["f","ckh","o"],1) == ("G","o")
    assert context(["p"],0) == ("<START>","<END>")
    row = dict(source_index=1,locus="l",page="p",group="g",fold=1,line="ok ckhok y")
    data,events = prepare([row],"OWN",audit)
    assert [e[3:5] for e in events] == [("plain","first"),("wrapped","inner"),("plain","inner")]
    model = fits(events,audit)[0]
    assert all(model["plain",r]["n"] == model["wrapped",r]["n"] for r in ROLES)
    assert model["wrapped","inner"]["n"] == 1
    target = model["wrapped","inner"]["target"]
    donor = model["plain","inner"]
    assert abs(float(sum(probabilities(target,donor,("<START>","o"))))-1) < 1e-12
    assert all(abs(float(a-b)) < 1e-12 for a,b in zip(target,probabilities(target,donor,("x","x")),strict=True))


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed == inputs.sources() and all(base.sha(p) == h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: context masking, equal donor exposure and normalization verified")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start,consumed = time.monotonic(),[]
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path,allowed[path],cap=CAP))
            result = evaluate(read,audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p:base.sha(p)}
            base.near(result,base.readgz(p),"gallows context transfer")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output,result,True)
        summaries = {v:{k:d[k] for k in ("support","summaries","excluded_lines") if k in d} for v,d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],views=summaries,
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
