"""Test common additive sign widths across individually feasible runs."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import io
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2015 as wrap

base, page, encode = wrap.base, wrap.page, wrap.encode
OUT = "results/E2016"
REG = "data/metadata/E2016_registration.json"
PROTOCOL = "experiments/E2016_SHARED_WRAP_WIDTH_PROTOCOL.md"
CODE = "tools/E2016.py"
SOURCE = {"results/E2015/producer.json.gz": "7206252f65eaf8cfa94ccf548173213f7896fe8b5daefd0e0ca839f08c0d63fa"}
VIEWS = ("ZL_EVA", "IT_EVA")
REPS = wrap.REPRESENTATIONS
HARD_SECONDS = 600


def read_geometry(path, digest):
    assert path in SOURCE or path.startswith(OUT+"/owned/")
    payload = (ROOT/path).read_bytes()
    assert len(payload) < 4*1024**2 and sha256(payload).hexdigest() == digest
    with gzip.GzipFile(fileobj=io.BytesIO(payload)) as body:
        raw = body.read(4*1024**2+1)
    assert len(raw) <= 4*1024**2
    result = json.loads(raw)
    assert result["protected_access"] is False and set(result["views"]) == set(VIEWS)
    return result


def fit_and_overflow(runs, rep, audit):
    panels = [r["representations"][rep] for r in runs]
    alphabet = sorted({c for p in panels for c in p["alphabet"]} - {"<gap>"})+["<gap>"]
    aligned = {}
    for chain, p in zip(runs, panels, strict=True):
        local = p["alphabet"]
        assert local == sorted(set(local[:-1]))+["<gap>"] and p["feasible"] is True
        if audit:
            def spread(row):
                d = dict(zip(local, row, strict=True))
                return [d.get(u, 0) for u in alphabet]
        else:
            indexes = [alphabet.index(u) for u in local]
            def spread(row):
                wide = [0]*len(alphabet)
                for i, x in zip(indexes, row, strict=True):
                    wide[i] = x
                return wide
        fit, overflow = ([spread(row) for row in p[key]] for key in ("fits","overflows"))
        ids = chain["chain"]
        assert len(ids)==len(fit)==len(overflow)+1
        assert all(type(n) is int and n>=0 for row in fit+overflow for n in row)
        for a, b in zip(fit[:-1],overflow,strict=True):
            assert b[-1]==a[-1]+1 and all(u<=v for u,v in zip(a,b,strict=True))
        aligned[ids[0]] = dict(chain=ids, fits=fit, overflows=overflow)
    assert len(aligned) == len(runs)
    return alphabet, aligned


def worst(data, w):
    a, b = data["fits"], data["overflows"]
    fit = [wrap.dot(row,w) for row in a]
    overflow = [wrap.dot(row,w) for row in b]
    j = max(range(len(a)),key=fit.__getitem__)
    i = min(range(len(b)),key=overflow.__getitem__)
    return overflow[i]-fit[j], j, i


def empty_weights(panels):
    return [([F(0)]*len(r["fits"]),[F(0)]*len(r["overflows"])) for r in panels]


def solve_active(panels, n, budget):
    uniform = [F(1,n)]*n
    active = [(k,*worst(r,uniform)[1:]) for k,r in enumerate(panels)]
    for _ in range(128):
        budget()
        a = [[u-v for u,v in zip(panels[k]["fits"][j],panels[k]["overflows"][i],strict=True)]+[1]
             for k,j,i in active]
        value, x, y = wrap.simplex(a+[[1]*n+[0]], [0]*len(a)+[1], [0]*n+[1],budget)
        if value == 0:
            weights = empty_weights(panels)
            size = sum(y[:-1])
            assert size>=1
            for (k,j,i), q in zip(active,y[:-1],strict=True):
                low, high = weights[k]
                low[j] += q/size
                high[i] += q/size
            return False, weights
        w = x[:-1]
        violations = [(k,j,i) for k,r in enumerate(panels)
                      for gap,j,i in (worst(r,w),) if gap<value]
        if not violations:
            return True, (w,value)
        assert not (set(active)&set(violations))
        active.extend(violations)
    raise RuntimeError("active width constraint iteration cap reached")


def unique_rows(rows):
    selected = {}
    for i,row in enumerate(rows):
        selected.setdefault(tuple(row),i)
    return [(i,row) for row,i in selected.items()]


def solve_capacity(panels, n, budget):
    k = len(panels)
    matrix, index = [], []
    for r, panel in enumerate(panels):
        for mode, key, orientation in ((0,"fits",1),(1,"overflows",-1)):
            for j, row in unique_rows(panel[key]):
                coeff = [0]*(k+1)
                coeff[r] = -orientation
                coeff[-1] = mode
                matrix.append([orientation*x for x in row]+coeff)
                index.append((r,mode,j))
    value, x, y = wrap.simplex(matrix+[[1]*n+[0]*(k+1)], [0]*len(index)+[1], [0]*(n+k)+[1],budget)
    if value>0:
        return True, (x[:n],value)
    weights = empty_weights(panels)
    for (r,mode,j), q in zip(index,y[:-1],strict=True):
        weights[r][mode][j] = q
    size = sum(sum(high) for _,high in weights)
    assert size>=1
    for low,high in weights:
        assert sum(high)>=sum(low)
        low[0]+=sum(high)-sum(low)
        low[:]=[q/size for q in low]
        high[:]=[q/size for q in high]
    return False, weights


def verify_proof(panels, n, feasible, proof):
    if feasible:
        w, margin = proof
        assert len(w)==n and min(w)>=0 and 0<sum(w)<=1 and margin>0
        for panel in panels:
            assert min(wrap.dot(row,w) for row in panel["overflows"]) >= (
                max(wrap.dot(row,w) for row in panel["fits"])+margin)
        return
    total = F(0)
    difference = [F(0)]*n
    for panel, (low,high) in zip(panels,proof,strict=True):
        assert min(low+high)>=0 and sum(low)==sum(high)
        total += sum(high)
        for j,(a,b) in enumerate(zip(zip(*panel["fits"],strict=True),
                                     zip(*panel["overflows"],strict=True),strict=True)):
            difference[j] += wrap.dot(a,low)-wrap.dot(b,high)
    assert total==1 and min(difference)>=0


def evaluate(data, audit, owned, budget, checkpoint, proof_sink):
    result = {}
    for j, v in enumerate(VIEWS):
        base_view = data["views"][v]
        orig = base_view["ledger"]
        sampled = {}
        coverage = {}
        for g,rows in sorted(orig.items()):
            chosen = [r for r in rows if all(r["representations"][rep]["feasible"] for rep in REPS)]
            coverage[g] = [len(rows),len(chosen)]
            if len(chosen)>=2:
                sampled[g] = chosen
        count = sum(map(len, sampled.values()))
        support = dict(groups=len(sampled),runs=count,passes=len(sampled)>=20 and count>=60)
        before = [sum(x[i] for x in coverage.values()) for i in (0,1)]
        if not owned:
            assert before == ([151,150] if v=="ZL_EVA" else [310,307])
        out = result[v] = dict(coverage=coverage,support=support,decision="UNASSESSABLE")
        checkpoint(dict(view=v,stage="GROUP_SUPPORT",**support))
        if not support["passes"]:
            continue
        ledger = {}
        solve = solve_capacity if audit else solve_active
        for g, roster in sampled.items():
            cells = {}
            for rep in REPS:
                alphabet, panel = fit_and_overflow(roster,rep,audit)
                pieces = list(panel.values())
                yes, proof = solve(pieces,len(alphabet),budget)
                verify_proof(pieces,len(alphabet),yes,proof)
                proof_sink(dict(view=v,group=g,representation=rep,feasible=yes,
                                certificate=wrap.serialize(proof)))
                cells[rep] = dict(alphabet=alphabet,geometry=panel,feasible=yes)
            ledger[g] = cells
            checkpoint(dict(view=v,stage="GROUP_PROOFS",group=g,runs=len(roster)))
            budget()
        prevalence = {g:float(all(not c["feasible"] for c in book.values())) for g,book in ledger.items()}
        effect = wrap.inference.interval(prevalence,2016000+100*j,audit,.10)
        count_by_map = {rep:sum(not group[rep]["feasible"] for group in ledger.values()) for rep in REPS}
        decision = "RECURRENT" if effect["positive"] else "OPEN" if sum(prevalence.values()) else "ZERO_JOINT_IN_SCOPE"
        out.update(ledger=ledger,effect=effect,by_representation=count_by_map,
                   joint_impossible=int(sum(prevalence.values())),decision=decision)
    names = [v for v in VIEWS if result[v]["decision"]=="RECURRENT"]
    if len(names)==2:
        outcome = "BOTH_RECURRENT"
    elif names:
        outcome = names[0]+"_RECURRENT"
    elif any(p["decision"]=="UNASSESSABLE" for p in result.values()):
        outcome = "UNASSESSABLE"
    else:
        outcome = "OPEN" if any(p["joint_impossible"] for p in result.values()) else "ZERO_JOINT_IN_SCOPE"
    return dict(outcome=outcome,views=result,protected_access=False)


def invented_run(g, k, reverse, n=2):
    a=[3,0,2]
    b=[0,5,4]
    o=[3,1,3]
    if reverse:
        a,b,o=([s[1],s[0],s[2]] for s in (a,b,o))
    fits=[a]*(n-1)+[b]
    overflows=[[a[0]+(not reverse),a[1]+reverse,a[-1]+1]]*(n-2)+[o]
    chain=[f"f{g}r.{35*k+i}" for i in range(1,n+1)]
    reps={rep:dict(alphabet=alphabet,fits=fits,overflows=overflows,feasible=True)
          for rep,alphabet in (("TYPED",["a","b","<gap>"]),("CANONICAL",["A1","A2","<gap>"]))}
    return dict(chain=chain,representations=reps)


def qualify(budget):
    head = invented_run(1,0,False)
    other = invented_run(1,1,True)
    same = invented_run(1,1,False,30)
    for records, want in (([head],True),([other],True),([head,same],True),([head,other],False)):
        alpha,a=fit_and_overflow(records,"TYPED",False)
        assert (alpha,a)==fit_and_overflow(records,"TYPED",True)
        rows=list(a.values())
        for solve in (solve_active,solve_capacity):
            yes,proof=solve(rows,len(alpha),budget)
            assert yes == want
            verify_proof(rows,len(alpha),yes,proof)
    tie=dict(fits=[[3,0],[5,0]],overflows=[[5,0]])
    for solve in (solve_active,solve_capacity):
        yes,proof=solve([tie],2,budget)
        assert not yes
        verify_proof([tie],2,yes,proof)


def fixture():
    ledger = {f"f{g}":[invented_run(g,0,False,30 if g==1 else 2),
                       invented_run(g,1,g%2==0),
                       invented_run(g,2,False)] for g in range(1,46)}
    return dict(views={v:dict(ledger=ledger) for v in VIEWS},protected_access=False)


def run_once(path, digest, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        if peak>=512*1024**2 or time.monotonic()-start>=HARD_SECONDS:
            raise RuntimeError("time or memory cap reached")
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress, (
             ROOT/out/f"{phase}_proofs.jsonl").open("xb") as proofs:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            def proof_sink(row):
                proofs.write(encode(row))
                proofs.flush()
                assert proofs.tell()<4*1024**2
            base.write(f"{out}/{phase}_source_journal.json",dict(path=path,sha256=digest))
            consumed.append(path)
            result=evaluate(read_geometry(path,digest),audit,owned,budget,checkpoint,proof_sink)
        budget()
        assert len(encode(result))<=4*1024**2
        base.write(f"{out}/{phase}_proof_receipt.json",
                   dict(sha256=base.sha(f"{out}/{phase}_proofs.jsonl"),freeze=freeze))
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    def budget():
        return
    out = OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify(budget)
        path=out+"/invented_geometry.json.gz"
        with gzip.open(ROOT/path,"xb") as stream:
            stream.write(encode(fixture()))
        for audit in (False,True):
            receipt=run_once(path,base.sha(path),out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS" and receipt["outcome"]=="BOTH_RECURRENT"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["support"]["passes"] and v["joint_impossible"]==22 for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["exact tie","compatible and incompatible shared widths","long duplicate constraints",
                "full-scale independent atomic proofs"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    audit="--audit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{path}"],cwd=ROOT)).hexdigest()==base.sha(path)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)))


if __name__=="__main__":
    main()
