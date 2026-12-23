"""Measure two separated replacements beyond constrained short-span operations."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2034 as inventory, E2053 as packed, E2037 as invented

base, page, encode = inventory.base, inventory.page, inventory.encode
bridge, ref, markers = inventory.bridge, inventory.ref, inventory.markers
SOURCE, VIEWS, MAPS = inventory.SOURCE, inventory.VIEWS, inventory.MAPS
OUT = "results/E2055"
REG = "data/metadata/E2055_registration.json"
PROTOCOL = "experiments/E2055_TWO_SEPARATED_REPLACEMENTS_PROTOCOL.md"
CODE = "tools/E2055.py"
HARD_SECONDS = 240
MODES = ("ADD_ONLY","ONE_REMOVED","NARROW","SEPARATED","OTHER")
SEPARATED = MODES.index("SEPARATED")


def is_subsequence(short, long):
    position = 0
    for unit in long:
        if position<len(short) and unit==short[position]:
            position += 1
    return position==len(short)


def shared_length(short,long):
    prior = [0]*(len(long)+1)
    for unit in short:
        row = [0]
        for j,other in enumerate(long,1):
            row.append(1+prior[j-1] if unit==other else max(prior[j],row[-1]))
        prior = row
    return prior[-1]


def single_span(short,long,audit):
    n=len(short)
    if audit:
        return min(right-left for left in range(n+1) for right in range(left,n+1)
                   if short[:left]==long[:left] and short[right:]==long[right+2:])
    prefix=next((i for i,(a,b) in enumerate(zip(short,long)) if a!=b),n)
    suffix=next((i for i,(a,b) in enumerate(zip(reversed(short),reversed(long))) if a!=b),n)
    return max(0,n-prefix-suffix)


def double_shape(short,long,audit):
    for j,k in combinations(range(len(short)),2):
        if k-j<2:
            continue
        one,two=long[j:j+2],long[k+1:k+3]
        if short[j] in one or short[k] in two:
            continue
        if audit:
            if short[:j]+one+short[j+1:k]+two+short[k+1:]==long:
                return True
        elif (short[:j]==long[:j] and short[j+1:k]==long[j+2:k+1]
              and short[k+1:]==long[k+3:]):
            return True
    return False


def classify(short,long,audit):
    n=len(short)
    assert n+2==len(long)
    if audit:
        retained=shared_length(short,long)
    elif is_subsequence(short,long):
        retained=n
    elif any(is_subsequence(short[:i]+short[i+1:],long) for i in range(n)):
        retained=n-1
    else:
        retained=n-2
    if retained==n:
        return 0
    if retained==n-1:
        return 1
    if single_span(short,long,audit)<=3:
        return 2
    return SEPARATED if double_shape(short,long,audit) else 4


def part_rows(target,widths,units,axis,audit,budget):
    book=inventory.cells(target,widths,True)
    base_pairs=0
    records=[]

    @lru_cache(maxsize=32768)
    def relation(x,y):
        a,b=units[x],units[y]
        return classify(a,b,audit) if len(a)<len(b) else classify(b,a,audit)

    def realized(a,b):
        row=[0]*len(MODES)
        for x,n in a.items():
            for y,m in b.items():
                row[relation(x,y)] += n*m
        return row

    for a,b in combinations(sorted(book),2):
        if a[0]==b[0]:
            continue
        left,right=book[a],book[b]
        informative=abs(a[axis+1]-b[axis+1])==2
        total=cross=0
        whole=[0]*len(MODES)
        found=[0]*len(MODES)
        if audit:
            for (p,x),(q,y) in product(left.items(),right.items()):
                size=x.total()*y.total()
                total += size
                if p!=q:
                    cross += size
                if informative:
                    for w,n in x.items():
                        for z,m in y.items():
                            k=relation(w,z)
                            whole[k] += n*m
                            if p!=q:
                                found[k] += n*m
        else:
            left_stock,right_stock=[sum(table.values(),Counter()) for table in (left,right)]
            total=left_stock.total()*right_stock.total()
            same=left.keys()&right.keys()
            cross=total-sum(left[p].total()*right[p].total() for p in same)
            if informative and cross:
                whole=realized(left_stock,right_stock)
                inside=[realized(left[p],right[p]) for p in same]
                found=[n-sum(row[j] for row in inside) for j,n in enumerate(whole)]
        base_pairs += cross
        if informative and cross:
            assert sum(whole)==total and sum(found)==cross and all(0<=a<=b for a,b in zip(found,whole,strict=True))
            records.append([list(a),list(b),total,cross,whole,found])
        budget()
    return dict(original_pairs=base_pairs,records=records)


def assessment(ledger,m,audit,seed):
    groups={}
    values={}
    for g,book in sorted(ledger.items()):
        parts=[p for x in book.values() for p in x]
        rows=[r for p in parts for r in p[m]["records"]]
        original=sum(p[m]["original_pairs"] for p in parts)
        before=sum(r[3] for r in rows)
        seen=[0]*len(MODES)
        expected=[F() for _ in MODES]
        for _,_,total,cross,whole,observed in rows:
            for i,count in enumerate(observed):
                seen[i]+=count
                expected[i]+=F(cross*whole[i],total)
        assert sum(seen)==sum(expected)==before
        groups[g]=dict(original_pairs=original,eligible=before,actual=seen,expected=[str(x) for x in expected])
        if before:
            values[g]=[packed.pack(1000*(a-b)/before) for a,b in zip(seen,expected,strict=True)]
    eligible=sum(x["eligible"] for x in groups.values())
    actual={mode:sum(x["actual"][i] for x in groups.values()) for i,mode in enumerate(MODES)}
    touched=sum(x["actual"][SEPARATED]>0 for x in groups.values())
    active=len(values)
    support=dict(eligible=eligible,groups=active,main_events=actual["SEPARATED"],main_groups=touched)
    passes=eligible>=5000 and active>=20 and actual["SEPARATED"]>=50 and touched>=15
    result=dict(status="UNASSESSABLE",support=support|dict(passes=passes),actual=actual,groups=groups,
                original_pairs=sum(x["original_pairs"] for x in groups.values()))
    if active:
        keys=[g for g,v in groups.items() if v["eligible"]]
        types=("observed","expected")
        means={typ:{mode:float(sum(F(groups[g][t][i])*1000/groups[g]["eligible"] for g in keys)/active)
                    for i,mode in enumerate(MODES)}
               for typ,t in zip(types,("actual","expected"),strict=True)}
        result["rates"]=means
    if passes:
        effect=inventory.roles.statistic({g:u[SEPARATED] for g,u in values.items()},seed,audit,F(1))
        result.update(status=inventory.replacement.decision(effect),effect=effect)
    return result


def verdict(panels):
    states=[p["status"] for p in panels]
    if "UNASSESSABLE" in states:
        return "UNASSESSABLE"
    if all(s=="POSITIVE" for s in states):
        return "SEPARATED_EXCESS"
    if all(s=="NEGATIVE" for s in states):
        return "SEPARATED_DEFICIT"
    if all(s=="EQUIVALENT" for s in states):
        return "EQUIVALENT"
    return "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        pages=defaultdict(lambda:defaultdict(list))
        for locus,row in sorted(entries[v].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
            pages[row["group"]][row["page"]].extend(ref.half.span(locus,row["tokens"]))
        units=({w:tuple(w) for w in canonical},canonical)
        widths={w:(len(w),len(u)) for w,u in canonical.items()}
        ledger,fits={},{}
        for f in sorted({folds[g] for g in pages}):
            fit=ref.hidden.WidthFit([x for g,b in pages.items() if folds[g]!=f
                                     for rows in b.values() for x in rows])
            fits[str(f)]=dict(familiar_types=len(fit.familiar),
                              familiar_sha=sha256(encode(sorted(fit.familiar))).hexdigest())
            for g,book in sorted(pages.items()):
                if folds[g]!=f:
                    continue
                dest=ledger[g]={}
                for p,rows in sorted(book.items()):
                    sides=ref.parity.divide(rows,audit) or ()
                    admitted=[inventory.replacement.admit(side,fit,False) for side in sides]
                    dest[p]=[{m:part_rows(side,widths,units[i],i,audit,budget) for i,m in enumerate(MAPS)} for side in admitted]
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,fold=f,pages=len(book)))
        panels={m:assessment(ledger,m,audit,2055000+100*vi+10*i) for i,m in enumerate(MAPS)}
        if not owned:
            assert all(p["original_pairs"]==inventory.ANCHORS[vi][0][0] for p in panels.values())
        views[v]=dict(ledger=ledger,panels=panels,fits=fits)
    return dict(outcome=verdict([p for v in views.values() for p in v["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    pairs=(("abcde","abcivde",0),("abcde","axxycde",1),("abcde","axyzcze",2),
           ("abcde","xxbcdyy",3),("abcde","wxyz123",4))
    for audit in (False,True):
        for short,long,k in pairs:
            assert classify(short,long,audit)==k
    small = ["".join(p) for p in product("ab",repeat=5)]
    wide = ["".join(p) for p in product("ab",repeat=7)]
    for short,long in product(small,wide):
        assert classify(short,long,False)==classify(short,long,True)
        assert single_span(short,long,False)==single_span(short,long,True)
    assert not double_shape("abcde","axyzcze",False)
    s,t=(0,5,5),(1,7,7)
    for audit in (False,True):
        for n,label in ((40,"POSITIVE"),(10,"NEGATIVE"),(25,"EQUIVALENT")):
            whole=[100,100,0,100,100]
            hit=[25,25,0,n,50-n]
            panel={str(g):{"p":[{MAPS[0]:dict(original_pairs=300,records=[[s,t,400,100,whole,hit]])}]} for g in range(50)}
            actual=assessment(panel,MAPS[0],audit,2055000)
            assert actual["status"]==label


def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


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
        assert len(encode(result)) < 4 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in invented.fixture():
                words,units,spans=(r[k].copy() for k in ("tokens","units","spans"))
                for i,word in ((0,"abcde"),(2,"xxbcdyy")):
                    words[i]=word
                    units[i]=["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in word]
                    spans[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units[i])]
                f.write(encode(r | dict(tokens=words, units=units, spans=spans)))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(x["support"]["eligible"]>0 and x["actual"]["SEPARATED"]>0
                   for v in result["views"].values() for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exhaustive binary span and deletion computations and known separate local witnesses",
                "independently counted role-width stock products and signed expected-rate checks",
                "complete normal-path invented archive passes and real receipt"]))
    print(out+"/qualification.json")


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
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
