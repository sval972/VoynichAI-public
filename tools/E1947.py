"""Decompose the learned half-pairing score by fixed grammar class."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
from math import fsum, isclose, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1592 as fixed_rule
from tools import E1632 as control
from tools import E1946 as detail

base, page, encode, markers = detail.base, detail.page, detail.encode, detail.markers
pairing, half, bridge = detail.pairing, detail.half, detail.bridge
VIEWS, ORIENTATIONS = detail.VIEWS, detail.ORIENTATIONS
DFA = fixed_rule.rule.DFA
SOURCE = detail.SOURCE | {DFA:fixed_rule.rule.DFA_HASH}
OUT = "results/E1947"
REG = "data/metadata/E1947_registration.json"
PROTOCOL = "experiments/E1947_GRAMMAR_CLASS_PAIRING_PROTOCOL.md"
CODE = "tools/E1947.py"
CLASSES = ("OUTSIDE","COMBINATION_REJECTED","ACCEPTED")
METRICS = ("JOIN", "BOTH", "CLASS_DELTA", "INSIDE_DELTA", "ORACLE_GAIN", "BOTH_OVER_ORACLE")


def classify(dfa, audit, owned):
    accepted, compatible = fixed_rule.grammar_view(dfa, audit, owned)

    @cache
    def category(word):
        if not compatible(word):
            assert not accepted(word)
            return 0
        return 2 if accepted(word) else 1
    return category


def score_event(remaining, category, join, both, chosen, audit):
    label = category[chosen]
    n = remaining[chosen]
    left, right = join[chosen]*n, both[chosen]*n
    assert n > 0 and left > 0 and right > 0
    if audit:
        full_join = sum(remaining[i]*join[i] for i in range(len(remaining)))
        full_both = sum(remaining[i]*both[i] for i in range(len(remaining)))
        subset = [i for i,k in enumerate(category) if k==label and remaining[i]]
        j_class = sum(remaining[i]*join[i] for i in subset)
        b_class = sum(remaining[i]*both[i] for i in subset)
        j = log2(Fraction(left,full_join))
        b = log2(Fraction(right,full_both))
        classes = log2(Fraction(b_class*full_join,j_class*full_both))
        inside = log2(Fraction(right*j_class,left*b_class))
        oracle = log2(Fraction(full_join,j_class))
    else:
        totals = [[0,0] for _ in CLASSES]
        subset = []
        for i,(count,k,wj,wb) in enumerate(zip(remaining,category,join,both,strict=True)):
            totals[k][0] += count*wj
            totals[k][1] += count*wb
            if k==label and count:
                subset.append(i)
        full_join, full_both = map(sum,zip(*totals,strict=True))
        j_class,b_class = totals[label]
        j,b = log2(left)-log2(full_join),log2(right)-log2(full_both)
        j_mass = log2(j_class)-log2(full_join)
        classes = log2(b_class)-log2(full_both)-j_mass
        inside = log2(right)-log2(b_class)-log2(left)+log2(j_class)
        oracle = -j_mass
    assert isclose(b-j,classes+inside,abs_tol=1e-10,rel_tol=1e-12)
    informative = any(both[i]*j_class != join[i]*b_class for i in subset)
    plural_classes = j_class < full_join
    return label,(j,b,classes,inside,oracle,b-j-oracle),informative,plural_classes


def page_row(rows, cells, orientation, key, category, audit):
    logs = [[] for _ in METRICS]
    counts = [0]*len(CLASSES)
    support = [0,0]
    accepted_inside = []
    for slot in rows:
        if slot.cell[0] == 1:
            counts[category(slot.word)] += 1
    for cell,_,fixed,actual,names,stock,matrices in cells:
        order = list(range(len(actual)))
        pairing.rng_for("slot order",*key,*cell,-1).shuffle(order)
        remaining = stock.copy()
        for i in order:
            if orientation == "HEAD_FIXED":
                labels = tuple(category(fixed[i]+b) for b in names)
            else:
                labels = tuple(category(b+fixed[i]) for b in names)
            label,values,informative,multiple = score_event(remaining,labels,matrices[i][0],matrices[i][3],actual[i],audit)
            counts[label] += 1
            support[0] += informative
            support[1] += multiple
            for values_for_metric,value in zip(logs,values,strict=True):
                values_for_metric.append(value)
            if label==2:
                accepted_inside.append(values[3])
            remaining[actual[i]] -= 1
        assert not any(remaining)
    assert sum(counts)==len(rows)
    return dict(slots=len(rows),classes=counts,support=support,scores=[round(fsum(x),8) for x in logs],
        accepted_inside=round(fsum(accepted_inside),8),
        stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())


def collect(ledger, seed, audit):
    slots = {g:sum(p["slots"] for p in pages.values()) for g,pages in ledger.items()}
    metrics = {}
    for i,name in enumerate(METRICS):
        by_group = {g:fsum(p["scores"][i] for p in pages.values())/slots[g] for g,pages in ledger.items()}
        metrics[name] = pairing.interval(by_group,seed+i,audit,.02)
    inside = {g: fsum(p["accepted_inside"] for p in pages.values())/slots[g] for g,pages in ledger.items()}
    metrics["ACCEPTED_INSIDE_PER_SLOT"] = pairing.interval(inside,seed+len(METRICS),audit,.02)
    gain = {g:fsum(p["scores"][1]-p["scores"][0] for p in pages.values())/slots[g] for g,pages in ledger.items()}
    metrics["TOTAL_GAIN"] = pairing.interval(gain,seed+len(METRICS)+1,audit,.02)
    assert isclose(metrics["TOTAL_GAIN"]["mean"],metrics["CLASS_DELTA"]["mean"]+
                   metrics["INSIDE_DELTA"]["mean"],abs_tol=1e-9)
    return metrics


def evaluate(raw,dfa,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    category = classify(dfa,audit,owned)
    views = {}
    gates = []
    for vi,view in enumerate(VIEWS):
        groups = defaultdict(lambda:defaultdict(list))
        fold_of = {}
        for locus,r in sorted(entries[view].items()):
            g,f = r["group"],r["fold"]
            assert fold_of.setdefault(g,f)==f
            groups[g][r["page"]].extend(half.span(locus,r["tokens"]))
        views[view] = {}
        for oi,orientation in enumerate(ORIENTATIONS):
            ledger = {}
            for fold in sorted(set(fold_of.values())):
                training = [rows for g,pages in groups.items() if fold_of[g]!=fold for rows in pages.values()]
                law = detail.Associations(training,orientation,audit)
                for g,pages in groups.items():
                    if fold_of[g] != fold:
                        continue
                    budget()
                    ledger[g] = {p:page_row(rows,detail.prepare(rows,law),orientation,(view,g,p,orientation),
                                           category,audit) for p,rows in pages.items()}
                    checkpoint(dict(view=view,orientation=orientation,stage="GROUP_CLASS_SCORED",group=g,pages=len(pages)))
            breadth = [sum(sum(r["support"][i] for r in rows.values())>0 for rows in ledger.values()) for i in range(2)]
            slots = [sum(r["support"][i] for rows in ledger.values() for r in rows.values()) for i in range(2)]
            gate = slots[0]>=200 and breadth[0]>=25
            gates.append(gate)
            views[view][orientation] = dict(pages=ledger,support=dict(groups=breadth,slots=slots,passes=gate),
                classes=[sum(r["classes"][i] for rows in ledger.values() for r in rows.values()) for i in range(len(CLASSES))])
    prefix = "GRAMMAR_CLASS_PAIRING_"
    if not all(gates):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    inside,within,oracle = [],[],[]
    for vi,view in enumerate(VIEWS):
        for oi,orientation in enumerate(ORIENTATIONS):
            p = views[view][orientation]
            info = collect(p["pages"],1947000+100*vi+20*oi,audit)
            p["metrics"] = info
            inside.append(info["INSIDE_DELTA"]["positive"])
            within.append(info["INSIDE_DELTA"]["equivalent"])
            oracle.append(info["BOTH_OVER_ORACLE"]["positive"])
    if all(inside) and all(oracle):
        verdict = "BEYOND_ORACLE"
    elif all(inside):
        verdict = "WITHIN_CLASS_SIGNAL"
    elif all(within):
        verdict = "CLASS_EXPLAINS_SCORE_AT_MARGIN"
    else:
        verdict = "OPEN"
    return dict(outcome=prefix+verdict,views=views,source_policy_counts=policy)


def qualify():
    for audit in (False,True):
        # Duplicate stock. Class-only reweighting cannot improve within a class.
        n, labels, baseline = [2,3,1,1], (2,2,1,0), (1,3,2,1)
        k,delta,inside,plural = score_event(n,labels,baseline,(7,21,4,3),0,audit)
        assert k==2 and plural and not inside
        assert abs(delta[3])<1e-12 and delta[5]<=0
        k,delta,inside,plural = score_event(n,labels,baseline,(13,3,2,1),0,audit)
        assert k==2 and plural and inside and delta[3]>0 and delta[5]>0
        # Supply a forced observed class. Oracle gain is exactly zero.
        k,delta,inside,plural = score_event([2,3,0,0],labels,baseline,(13,3,2,1),0,audit)
        assert k==2 and inside and not plural and abs(delta[4])<1e-12
        toy = control.toy_dfa(["aab","abba","abbab","abbaa"],["a","b"])
        category = classify(toy,audit,True)
        assert [category(w) for w in ("aab","bbb","bbc","bbbbbb")]==[2,1,0,0]


def fixture(out):
    path = out+"/invented.jsonl.gz"
    with gzip.open(ROOT/path,"xb") as stream:
        for row,split,folds in detail.fixture():
            stream.write(encode(row))
    dfa = out+"/invented_dfa.json"
    compatible = ["aaabaa","caabad","bbabaa","dbabad","baabca","ababca","cabbaa","cabdab"]
    base.write(dfa,control.toy_dfa(compatible,list("abcd")))
    return {path:base.sha(path),dfa:base.sha(dfa)},split,folds


def run_once(paths,split,folds,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned,source=paths))

    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180,"RESOURCE_CAP"

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress, (
                ROOT/out/f"{phase}_source_journal.jsonl").open("xb") as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2

            def intake(path,digest,dfa):
                budget()
                assert path not in consumed and paths[path]==digest
                journal.write(encode(dict(path=path,sha256=digest)))
                journal.flush()
                consumed.append(path)
                if dfa:
                    return fixed_rule.read_archive(path,digest,True)
                return markers.edits.read_archive(path,digest,True)

            (text,td),(grammar,gd) = paths.items()
            assert text.endswith(".jsonl.gz") and grammar.endswith("_dfa.json" if owned else "/dfa.json")
            result = evaluate(intake(text,td,False),intake(grammar,gd,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        paths,split,folds = fixture(out)
        for audit in (False,True):
            receipt = run_once(paths,split,folds,out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result = base.readgz(out+"/producer.json.gz")
        assert all(v["support"]["passes"] for panel in result["views"].values() for v in panel.values())
        assert all(v["metrics"]["INSIDE_DELTA"]["positive"] for panel in result["views"].values() for v in panel.values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["duplicate stocks, within-class counterexample and class-only null","forced and mixed classes",
                "independent integer/rational joins and grammar traversals","both full-sized invented paths"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
