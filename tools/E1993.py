"""Calibrate the directed edit-role odds constraint in paired readable writing."""

from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1989 as historical
from tools import E1992 as orientation

history = historical.history
ref, base, page, encode = historical.ref, historical.base, historical.page, historical.encode
SOURCE, FORMS = historical.SOURCE, historical.FORMS
AREA, LAWS = orientation.AREA, orientation.LAWS
OUT = "results/E1993"
REG = "data/metadata/E1993_registration.json"
PROTOCOL = "experiments/E1993_HISTORICAL_ROLE_ORIENTATION_PROTOCOL.md"
CODE = "tools/E1993.py"


def score_page(segments, fits, audit):
    known = [[r for r in side if all(x.word in spec[0].familiar
                                   for x,spec in zip(r[1:], fits, strict=True))] for side in segments]
    held = []
    for i,target in enumerate(known):
        forms = {}
        for j,(fit,prior,graph,typed) in enumerate(fits):
            forms[FORMS[j]] = orientation.part([x[j+1] for x in target], [x[j+1] for x in known[1-i]],
                                               fit,prior,graph,typed,audit)
        cells = [q["cross"] for q in forms.values()]
        a,b = [[(x["roles"],x["pairs"]) for x in c] for c in cells]
        assert a == b
        held.append(dict(familiar=len(target), changed=sum(x.word!=y.word for _,x,y in target),
                         forms=forms, pair_opportunities=sum(n for _,n in a),
                         aligned_sha256=sha256(encode([(rid,x.line,x.index,x.cell[1])
                                                        for rid,x,y in target])).hexdigest()))
    return held


def odds_change(left, right, law, audit):
    assert left["pairs"] == right["pairs"]
    a,b = (r["values"][0] for r in (left,right))
    scale = F(1000, left["pairs"]*AREA)
    observed = (b["signed"] - a["signed"])*AREA
    if audit:
        bounds = [(b["signed"]*AREA-b["odds"][law][i])-(a["signed"]*AREA-a["odds"][law][1-i])
                  for i in (1,0)]
    else:
        bounds = [observed+a["odds"][law][1-i]-b["odds"][law][i] for i in (1,0)]
    assert bounds[0] <= bounds[1]
    return [scale*d for d in bounds]


def evaluate(raw, audit, budget, checkpoint, owned):
    rows,lineage = historical.lines_from(raw,audit,budget,owned)
    population,geometry = historical.project(rows,owned)
    fold_of = {p:history.control.history_fold(p) for p in population}
    ledger = {}
    for f in sorted(set(fold_of.values())):
        fit_pages = [p for p in population if fold_of[p] != f]
        fits = []
        for i in range(len(FORMS)):
            fit = ref.hidden.WidthFit([x[i+1] for p in fit_pages for side in population[p] for x in side])
            prior = ref.local_profiles([],fit,{0,1,2},audit)
            graph = ref.Graph(fit.familiar,audit)
            fits.append((fit,prior,graph,orientation.typed_graph(graph)))
        for p in sorted(population):
            if fold_of[p] != f:
                continue
            original = geometry[p]
            record = ledger[p] = original | dict(fold=f)
            if original["both_parities"]:
                record["parts"] = score_page(population[p],fits,audit)
            checkpoint(dict(stage="HISTORICAL_EDIT_ORIENTATION",page=p,fold=f,
                            eligible=original["both_parities"]))
            budget()
    held = {p:parts for p,q in ledger.items() if (parts:=q.get("parts"))
            and sum(x["pair_opportunities"] for x in parts)}
    records = {v:{p:orientation.group_totals([x["forms"][v] for x in seq])
                  for p,seq in held.items()} for v in FORMS}
    support = dict(pages=len(held),pairs=sum(x["pair_opportunities"] for seq in held.values() for x in seq),
                   changed_positions=sum(x["changed"] for seq in held.values() for x in seq),
                   changed_pages=sum(any(x["changed"] for x in seq) for seq in held.values()))
    if not owned:
        assert (support["pages"],support["pairs"],support["changed_positions"]) == (119,173528,7783)
    support["paired_change_passes"] = support["changed_positions"]>=100 and support["changed_pages"]>=25
    summaries = {}
    comparable = {}
    for j,v in enumerate(FORMS):
        z = summaries[v] = orientation.summarize(records[v],1993000+1000*j,audit)
        comparable[v] = None if not z["support"]["passes"] else all(
            r["SEPARATION"]["positive"] and r["ODDS"]["negative"]
            for r in z["effects"]["BOTH"].values())
    result = dict(ledger=ledger,lineage=lineage,support=support,forms=summaries,comparable=comparable,
                  protected_access=False,quanta=AREA)
    paired = {}
    if None not in comparable.values() and support["paired_change_passes"]:
        for i,law in enumerate(LAWS):
            left,right = (records[v] for v in FORMS)
            effects = {p:odds_change(left[p],right[p],i,audit) for p in held}
            stats = orientation.words.roles.statistic(effects,1993900+i,audit,1)
            status = next((name for flag,name in (("positive","INCREASE"),("negative","DECREASE"),
                                                 ("equivalent","EQUIVALENT")) if stats[flag]),"OPEN")
            paired[law] = dict(status=status,statistics=stats)
    a,b = [comparable[v] for v in FORMS]
    if a and b:
        outcome = "COMPARABLE_IN_BOTH"
    elif a:
        outcome = "COMPARABLE_IN_FACS"
    elif b:
        outcome = "COMPARABLE_IN_DIPL"
    elif a is None or b is None:
        outcome = "UNASSESSABLE"
    else:
        outcome = "NO_COMPARABLE_OVERSTATEMENT"
    paired_status = "UNASSESSABLE"
    if paired:
        a,b = [paired[k]["status"] for k in LAWS]
        paired_status = a if a == b else "MARGINAL_SENSITIVE"
    return result | dict(outcome=outcome,paired=paired_status,paired_differences=paired)


def fixture():
    rec = historical.historical.historical.historical.previous.rec
    index = 0
    early = ("aaaa","aaaa","aaao","aaaa","aaad")
    late = ("aaad","aaa","aaa","aaao","aaa")
    for i in range(34):
        page = f"owned-role-{i}"
        for line in range(12):
            if line == 4:
                yield rec(index,page,line,"",excluded=True)
                index += 1
                continue
            names = [early[(i+line)%len(early)]]
            names += [("aaao","aaa","aaad","aaaa")[(j+line)%4] for j in range(10)]
            names += [late[(i+line)%len(late)]]
            for j,w in enumerate(names):
                yield rec(index,page,line,w,"ee" if (j+line+i)%7==0 else None)
                index += 1


def qualify():
    orientation.qualify()
    j = AREA
    x = dict(pairs=5,values=[dict(signed=1,odds=[[j//2,j//2],[0,0]])])
    y = dict(pairs=5,values=[dict(signed=2,odds=[[j, j+j//4],[j,j]])])
    assert odds_change(x,y,0,True)==odds_change(x,y,0,False)==[F(50),F(100)]
    assert odds_change(x,y,1,True)==odds_change(x,y,1,False)==[F(0),F(0)]
    owned_raw = b"".join(map(encode,fixture()))
    phase = [historical.lines_from(owned_raw,b,lambda:None,True) for b in (False,True)]
    assert phase[0]==phase[1]
    _,scope = historical.project(phase[0][0],True)
    assert len(scope)==34 and all(v["both_parities"] for v in scope.values())
    assert all(v["original_parity"]==[6,6] and v["disposition"].get("EXCLUDED_RECORD")==1
               for v in scope.values())


def run_once(path,digest,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<900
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
        assert result["support"]["paired_change_passes"]
        assert all(v["support"]["passes"] for v in result["forms"].values())
        assert set(result["paired_differences"])==set(LAWS)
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
