"""Test time direction of matched near spellings without a reuse-rate fit."""
from collections import Counter, defaultdict, deque
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2101 as prior, E2109 as inventory

fixed, grouped, memory = inventory.fixed, inventory.grouped, inventory.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
OUT = "results/E2117"
REG = "data/metadata/E2117_registration.json"
PROTOCOL = "experiments/E2117_NEAR_VARIANT_TIME_DIRECTION_PROTOCOL.md"
CODE = "tools/E2117.py"
LAGS = tuple(range(1,7))
PANELS = {"FULL":(100,20),"NEAR":(60,15),"LATER":(60,15),"SAME_LINE":(60,15)}
MARGIN = Fraction(1,50)


def fit(rows,audit,budget):
    numbers=defaultdict(Counter)
    if audit:
        for role in sorted({r["role"] for r in rows}):
            numbers[role]=Counter(r["word"] for r in rows if r["role"]==role)
            budget()
    else:
        for r in rows:
            numbers[r["role"]][r["word"]]+=1
        budget()
    stock={r["word"] for r in rows}
    evidence=dict(role_types={r:len(x) for r,x in numbers.items()},
                  role_counts={r:x.total() for r,x in numbers.items()},stock_size=len(stock),
                  rank_sha256=sha256(encode({role:dict(counts) for role,counts in numbers.items()})).hexdigest())
    assert sum(evidence["role_counts"].values())==len(rows)
    return numbers,stock,evidence


def pairs(tape,audit):
    if audit:
        for lag in LAGS:
            yield from ((lag,a,b) for a,b in zip(tape,tape[lag:]))
    else:
        recent=deque(maxlen=LAGS[-1])
        for b in tape:
            yield from ((lag,a,b) for lag,a in enumerate(reversed(recent),1))
            recent.append(b)


@lru_cache(maxsize=30000)
def relation(left,right):
    if left==right:
        return "equal"
    if (len(left),left.startswith("q"),left.endswith("y"))!=(
            len(right),right.startswith("q"),right.endswith("y")):
        return "shape"
    return "near" if sum(a!=b for a,b in zip(left,right,strict=True))==1 else "distant"


def scan(tapes,counts,audit,budget):
    roster=Counter()
    direction={k:Counter() for k in PANELS}
    by_lag={lag:Counter() for lag in LAGS}
    identities=[]
    for key,tape in sorted(tapes.items()):
        current=counts[key[1]]
        roster["pairs"]+=sum(max(0,len(tape)-lag) for lag in LAGS)
        seen=0
        for lag,a,b in pairs(tape,audit):
            if seen%256==0:
                budget()
            seen+=1
            left,right=a["word"],b["word"]
            label=relation(left,right) if left<=right else relation(right,left)
            if label!="near":
                roster[label]+=1
                continue
            roster["geometric_near"]+=1
            count_left,count_right=current[left],current[right]
            if min(count_left,count_right)==0:
                roster["unknown"]+=1
                continue
            if count_left==count_right:
                roster["tied_rank"]+=1
                continue
            common_first=int(count_left>count_right)
            line=a["locus"]==b["locus"]
            roster["eligible"]+=1
            names=["FULL","NEAR" if lag<=2 else "LATER"]
            if line:
                names.append("SAME_LINE")
            for name in names:
                direction[name].update(events=1,common_first=common_first)
            by_lag[lag].update(events=1,common_first=common_first)
            identities.append((key,lag,a["source_line_start"],a["i"],b["source_line_start"],b["i"],
                               sha256(encode([left,right])).hexdigest(),count_left,count_right,int(line)))
        assert seen==sum(max(0,len(tape)-lag) for lag in LAGS)
    assert roster["pairs"]==sum(roster[x] for x in ("equal","shape","distant","geometric_near"))
    assert roster["geometric_near"]==sum(roster[x] for x in ("unknown","tied_rank","eligible"))
    n,j=direction["FULL"]["events"],direction["FULL"]["common_first"]
    assert n==roster["eligible"]==sum(c["events"] for c in by_lag.values())
    assert j==sum(c["common_first"] for c in by_lag.values())
    assert n==direction["NEAR"]["events"]+direction["LATER"]["events"] and 0<=j<=n
    return roster,direction,by_lag,sha256(encode(sorted(identities))).hexdigest()


def group_record(rows,counts,stock,budget,audit=False):
    ordered=sorted(rows,key=lambda r:(r["page"],r["source_line_start"],r["i"]))
    assert rows==ordered
    tapes=defaultdict(list)
    for row in ordered:
        tapes[row["page"],row["role"]].append(row)
    assert len(stock)>0
    roster,panels,lag,proof=scan(tapes,counts,audit,budget)
    return dict(all_words=len(rows),counts={k:roster[k] for k in ("pairs","equal","shape","distant",
                  "geometric_near","unknown","tied_rank","eligible")},
                panels={k:{x:c[x] for x in ("events","common_first")} for k,c in panels.items()},
                per_lag={str(k):{x:c[x] for x in ("events","common_first")} for k,c in lag.items()},
                identity_sha256=proof)


def assess(book,panel,seed,audit):
    cells={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["events"]}
    n,groups=sum(r["events"] for r in cells.values()),len(cells)
    common=sum(r["common_first"] for r in cells.values())
    mn,mg=PANELS[panel]
    ok=n>=mn and groups>=mg
    observations={g:float(Fraction(r["common_first"],r["events"])-Fraction(1,2)) for g,r in cells.items()}
    return dict(support=dict(slots=n,groups=groups,common_first=common,rare_first=n-common,passes=ok),
                test=memory.infer(observations,seed,audit,MARGIN) if ok else dict(status="UNASSESSABLE"))


def verdict(views):
    status=tuple(v["panels"]["FULL"]["test"]["status"] for v in views.values())
    if "UNASSESSABLE" in status:
        return "UNASSESSABLE"
    outcomes={"POSITIVE":"COMMON_FIRST_DIRECTION","NEGATIVE":"RARE_FIRST_DIRECTION",
              "EQUIVALENT":"PRACTICAL_REVERSAL_PARITY"}
    return outcomes.get(status[0],"OPEN_OR_MIXED") if status[0]==status[1] else "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    recorded=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=recorded[v]
        assert len(rows)==(5000,12676)[vi]
        ids=sorted({r["fold"] for r in rows})
        assert len(ids)==5
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book,fits={},{}
        for h in ids:
            build=[r for r in rows if r["fold"]!=h]
            train={r["group"] for r in build}
            held={g for g in groups if folds[g]==h}
            assert train and held and not train&held and train|held==set(groups)
            models,stock,evidence=fit(build,audit,budget)
            fits[str(h)]=dict(train=sorted(train),held=sorted(held),train_slots=len(build),fit=evidence,
                              stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            for g in sorted(held):
                assert g not in book
                book[g]=group_record(groups[g],models,stock,budget,audit)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["counts"]["eligible"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2117000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)
def qualify():
    names=("abc","dbc","eee","fff","ggg","hhh","iii","jjj")
    counts={"INTERIOR":Counter({"abc":40,"dbc":12}|{w:10 for w in names[2:]})}
    tape=[dict(word=w,locus="f999r."+str(i//4),source_line_start=i//4,i=i%4+1)
          for i,w in enumerate(names*18)]
    fixtures={("f999r","INTERIOR"):tape}
    reversed_={("f999r","INTERIOR"):tape[::-1]}
    for audit in (False,True):
        roster,control,lag,_=scan(fixtures,counts,audit,lambda:None)
        backwards,direction,left,_=scan(reversed_,counts,audit,lambda:None)
        assert roster==backwards
        assert control["FULL"]["events"]==18
        assert control["FULL"]["common_first"]==18
        for a,b in zip(control.values(),direction.values(),strict=True):
            assert a["events"]==b["events"] and a["common_first"]+b["common_first"]==a["events"]
        assert all(a["common_first"]+b["common_first"]==a["events"]==b["events"]
                   for a,b in zip(lag.values(),left.values(),strict=True))
        assert scan(fixtures,counts,not audit,lambda:None)[:3]==(roster,control,lag)

    # Detailed balance for a nontrivial stationary reversible three-state law.
    matrix=((Fraction(2,3),Fraction(1,3),Fraction(0)),(Fraction(1,3),)*3,
            (Fraction(0),Fraction(1,3),Fraction(2,3)))
    power=matrix
    for _ in LAGS:
        assert power[0][1]==power[1][0]
        power=tuple(tuple(sum(power[i][k]*matrix[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    assert relation("abc","dbc")=="near" and relation("abc","abcy")=="shape"
    assert relation("qabc","dabc")=="shape" and relation("abc","abd")=="near"
    assert relation("abc","cbf")=="distant"


def verify_producer_receipt(out, freeze, expected_path):
    fixed.verify_producer_receipt(out, freeze, expected_path)


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 768 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 8 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in prior.event_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("FULL",))
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact opposite orientation on tape reversal and reversible stationary controls",
                     "independent fixed lag enumerators and stored off-fold word ranks",
                     "full invented physical folds and native-shaped event support"]))
    print(out + "/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"] == "PASS"
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{p}"], cwd=ROOT)).hexdigest() == base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT, freeze, next(iter(SOURCE)))
    result = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
