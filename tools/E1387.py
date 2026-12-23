"""Score cross-Currier full-alphabet junction interactions at fixed pair margins."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1386 as annotation

base, archive = annotation.base, annotation.archive
META, LABELS = annotation.META, annotation.LABELS
REG = "data/metadata/E1387_registration.json"
OUT = "results/E1387"
METRICS = ("transfer", "premium")


def sources():
    return base.SOURCES | {META: annotation.sources()[META]}


def boundary_events(row, audit):
    words = row["line"].split(" ")
    pairs = ((words[i-1], words[i]) for i in range(1, len(words))) if audit else zip(words, words[1:])
    for i, (a, b) in enumerate(pairs, 1):
        role = "SECOND" if i == 1 else "LAST" if i == len(words)-1 else "INTERIOR"
        yield (role, min(4,len(a)), min(4,len(b))), (row["source_index"], i, a[-1], b[0])


def pair_halves(events, audit):
    ordered = sorted(events, key=lambda e: e[:2])
    half = len(ordered)//2
    if audit:
        pairs = [(ordered[i], ordered[i+half]) for i in range(half)]
    else:
        pairs = list(zip(ordered[:half], ordered[half:2*half], strict=True))
    return pairs, ordered[2*half:]


def choice_status(left, right):
    if left[0] == right[0]:
        return "SAME_LINE"
    if left[2] == right[2] or left[3] == right[3]:
        return "EQUAL_MARGIN"
    if (left[2] == "y") == (right[2] == "y") or (left[3] == "q") == (right[3] == "q"):
        return "NON_QY"
    return "QY_CHANGES"


def tally(pairs):
    return dict(pairs=len(pairs), groups=len({p["group"] for p in pairs}),
                folds=len({p["fold"] for p in pairs}))


def prepare(frame, labels, audit):
    inventory, cells, identities = [], defaultdict(list), []
    group_folds = {}
    for r in frame:
        g = r["group"]
        assert g in labels and group_folds.setdefault(g, r["fold"]) == r["fold"]
        identities.append({k: r[k] for k in ("source_index", "locus", "page", "group", "fold")} | {"label":labels[g]})
        for (role, n, m), event in boundary_events(r, audit):
            inventory.append((g,r["fold"],labels[g],role,event[2],event[3]))
            cells[g,role,n,m].append(event)
    assert len(inventory) == sum(r["K"]-1 for r in frame)
    ledger, unpaired = [], []
    for (g,role,n,m), events in sorted(cells.items()):
        pairs, rest = pair_halves(events, audit)
        keys = dict(group=g, fold=group_folds[g], label=labels[g], role=role, lengths=[n,m])
        ledger.extend(keys | dict(left=list(a), right=list(b), status=choice_status(a,b)) for a,b in pairs)
        unpaired.extend(keys | dict(event=list(e)) for e in rest)
    assert 2*len(ledger)+len(unpaired) == len(inventory)
    admitted = [r for r in ledger if r["label"] in LABELS and r["status"] in ("NON_QY","QY_CHANGES")]
    active_folds = sorted({r["fold"] for r in admitted})
    support = {label: {"all": tally([p for p in admitted if p["label"] == label]),
                       "non_qy": tally([p for p in admitted if p["label"] == label and p["status"] == "NON_QY"])}
               for label in LABELS}
    donor = {}
    for f in active_folds:
        donor[str(f)] = {}
        for label in LABELS:
            fitting = [r for r in inventory if r[1] != f and r[2] == label]
            donor[str(f)][label] = dict(events=len(fitting), groups=len({r[0] for r in fitting}))
    passes = all(s["non_qy"]["pairs"] >= 60 and s["non_qy"]["groups"] >= 6 and s["non_qy"]["folds"] >= 3
                 for s in support.values())
    passes = passes and all(x["events"] >= 200 and x["groups"] >= 5 for d in donor.values() for x in d.values())
    exclusions = Counter("UNKNOWN_OR_MIXED" if p["label"] not in LABELS else p["status"]
                         for p in ledger if p["label"] not in LABELS or p["status"] in ("SAME_LINE", "EQUAL_MARGIN"))
    assert sum(exclusions.values()) + len(admitted) == len(ledger)
    status = dict(passes=passes, cohorts=support, donors=donor, events=len(inventory), unpaired=len(unpaired),
                  exclusions=dict(exclusions))
    return dict(identities=identities, ledger=ledger, unpaired=unpaired, support=status), inventory, admitted, active_folds


def fitted_tables(inventory, folds, audit):
    if audit:
        total = Counter((label,role,a,b) for _,_,label,role,a,b in inventory if label in LABELS)
        removed = defaultdict(Counter)
        for _,f,label,role,a,b in inventory:
            if label in LABELS:
                removed[f][label,role,a,b] += 1
        return {f: total-removed[f] for f in folds}
    return {f: Counter((label,role,a,b) for _,own,label,role,a,b in inventory if own != f and label in LABELS)
            for f in folds}


def probability(left, right, table, label, role, audit):
    a,x = left[2:]
    b,y = right[2:]
    ax, by, ay, bx = (2*table[label,role,i,j]+1 for i,j in ((a,x),(b,y),(a,y),(b,x)))
    if audit:
        return F(1,1)/(1+F(ay*bx,ax*by))
    return F(ax*by, ax*by+ay*bx)


def score(view, inventory, pairs, folds, audit, view_index):
    tables = fitted_tables(inventory, folds, audit)
    by_label = defaultdict(list)
    for p in pairs:
        label, role, table = p["label"], p["role"], tables[p["fold"]]
        other = "A" if label == "B" else "B"
        args = (p["left"], p["right"], table)
        own_p = probability(*args, label, role, audit)
        other_p = probability(*args, other, role, audit)
        assert 0 < own_p < 1 and 0 < other_p < 1
        by_label[label].append(p | dict(own_p=str(own_p), other_p=str(other_p)))
    summaries = {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for i,label in enumerate(LABELS):
        summaries[label] = {}
        for subset in ("all", "non_qy"):
            groups = defaultdict(list)
            for p in by_label[label]:
                if subset == "all" or p["status"] == "NON_QY":
                    other_p, own_p = F(p["other_p"]), F(p["own_p"])
                    groups[p["group"]].append((log2(float(2*other_p)), log2(float(own_p/other_p))))
            summaries[label][subset] = {}
            for j, metric in enumerate(METRICS):
                rows = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[j] for r in rs)) for g,rs in sorted(groups.items())]
                summaries[label][subset][metric] = sampler(rows,1387000+2*view_index+i)["summary"]
    fits = {str(f): [[*key,n] for key,n in sorted(c.items())] for f,c in tables.items()}
    return view | dict(scored=dict(by_label), fits=fits, summaries=summaries)


def complete(prepared, audit):
    if not all(p[0]["support"]["passes"] for p in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v:p[0] for v,p in prepared.items()}, summaries={}, decisions={})
    views = {v:score(*p,audit,i) for i,(v,p) in enumerate(prepared.items())}
    summaries = {v:d["summaries"] for v,d in views.items()}

    def positive(label, metric):
        stats = [v[label]["non_qy"][metric] for v in summaries.values()]
        return all(s["mean"] > .02 and s["low"] > 0 for s in stats)

    transfer = all(positive(label,"transfer") for label in LABELS)
    premium = {label:positive(label,"premium") for label in LABELS}
    small = all(-.02 <= v[label]["non_qy"]["premium"]["low"] and v[label]["non_qy"]["premium"]["high"] <= .02
                for v in summaries.values() for label in LABELS)
    decisions = dict(bidirectional_transfer=transfer, cohort_premium=premium, small_premium=small)
    return dict(outcome="DISCRIMINATING_SIGNAL" if transfer or any(premium.values()) or small else "UNRESOLVED",
                views=views, summaries=summaries, decisions=decisions)


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    meta = read(META)
    prepared = {}
    for v in base.VIEWS:
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        labels = annotation.labels(meta,v,split,folds)
        prepared[v] = prepare(frame,labels,audit)
        assert (len(frame), prepared[v][0]["support"]["events"]) == ((682,5000) if v == "ZL_EVA" else (1575,12676))
    return complete(prepared,audit)


def selfcheck(audit):
    a,b = (0,1,"y","q"),(1,1,"o","k")
    c,d = (2,2,"n","q"),(3,2,"l","k")
    assert choice_status(a,b) == "QY_CHANGES" and choice_status(c,d) == "NON_QY"
    assert pair_halves([b,d,a,c,(4,1,"y","q")], audit) == ([(a,c),(b,d)], [(4,1,"y","q")])
    inventory = [("g",0,"A","SECOND","y","q"),("h",1,"A","SECOND","y","q")]
    table = fitted_tables(inventory,[0],audit)[0]
    assert table["A","SECOND","y","q"] == 1
    p = probability(a,b,table,"A","SECOND",audit)
    assert p == F(3,4)
    assert probability((0,1,"y","k"),(1,1,"o","q"),table,"A","SECOND",audit) == 1-p
    weights = {(x,y):2*table["A","SECOND",x,y]+1 for x in ("y","o") for y in ("q","k")}
    rescaled = {(x,y):w*(7 if x=="y" else 11)*(2 if y=="q" else 5) for (x,y),w in weights.items()}
    assert F(rescaled["y","q"]*rescaled["o","k"],rescaled["y","k"]*rescaled["o","q"]) == p/(1-p)
    qy = lambda x,y: (x == "y") and (y == "q")
    assert qy(c[2],c[3])+qy(d[2],d[3]) == qy(c[2],d[3])+qy(d[2],c[3])
    # A failed joint gate must return before touching deliberately invalid fit inputs.
    prepared = {"z": ({"support":{"passes":False}}, None), "i": ({"support":{"passes":True}}, None)}
    assert complete(prepared,audit)["outcome"] == "UNASSESSABLE_SUPPORT"


def main(audit, preflight):
    selfcheck(audit)
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed == sources() and all(base.sha(p) == h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    if preflight:
        print(f"{phase}: pair assignment, fixed margins and joint gate fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start, consumed = time.monotonic(), []
    cap = 4*1024**2
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                assert p in allowed and p not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                if p == META:
                    with (ROOT/p).open("rb") as source:
                        blob = source.read(cap+1)
                    assert len(blob) <= cap and sha256(blob).hexdigest() == allowed[p]
                else:
                    blob = archive.read_once(p,allowed[p],cap=cap)
                return json.loads(blob)

            result = evaluate(read,audit)
        assert set(consumed) == set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p:base.sha(p)}
            base.near(result,base.readgz(p),"cross-Currier junction transfer")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < cap
        base.write(output,result,True)
        assert time.monotonic()-start < 90
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"],
                       support={v:d["support"] for v,d in result["views"].items()}, decisions=result["decisions"],
                       summaries=result["summaries"], outputs={output:base.sha(output)},
                       sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
