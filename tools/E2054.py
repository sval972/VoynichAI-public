"""Test whether a follower ending distinguishes documented same expansions."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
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
OUT = "results/E2054"
REG = "data/metadata/E2054_registration.json"
PROTOCOL = "experiments/E2054_DOCUMENTED_FOLLOWER_CONTEXT_PROTOCOL.md"
CODE = "tools/E2054.py"
HARD_SECONDS = 360


def following(projected):
    pages = defaultdict(list)
    for row in projected:
        p, line = row["page"], row["line"]
        fac, dipl = [tuple(map("".join,row["forms"][k])) for k in ("facs","dipl")]
        for j, (rid, f, d) in enumerate(zip(row["ids"],fac,dipl,strict=True)):
            successor = fac[j+1] if j+1<len(fac) else None
            pages[p].append((rid,line,f,d,int(j>0),successor))
    return pages


def marked_queries(raw, audit, budget):
    queries = set()
    for i, line in enumerate(raw.splitlines()):
        if i % 2048 == 0:
            budget()
        row = json.loads(line)
        if row["status"]=="accepted" and row["class"]=="marked_changed":
            if known.location(row,audit)[0]=="EXACT_MARKER":
                queries.add(row["record_id"])
    return queries


def row_counts(r, stock, options):
    _,line,_,truth,_,neighbor = r
    if neighbor is None:
        return dict(status="NO_SUCCESSOR",cells=[],counts=[0]*5)
    table = defaultdict(lambda:[[0,0,0],[0,0,0]])
    all_ = [0]*5
    n_last = neighbor[-1]
    for word in options:
        for _, other_line, _, expansion, role, follower in stock[word]:
            if other_line == line:
                all_[0] += 1
                continue
            if follower is None:
                all_[1] += 1
                continue
            match = int(expansion == truth)
            all_[2 + match] += 1
            literal = int(word == truth)
            all_[4] += literal
            pair = table[role,len(follower)][match]
            pair[0] += 1
            pair[1] += int(follower[-1] == n_last)
            pair[2] += literal
    cells = [[*k,*both] for k,both in sorted(table.items()) if all(x[0] for x in both)]
    if cells:
        status="MATCHED"
    elif all_[2] and all_[3]:
        status="NO_MATCHED_ROLE_WIDTH"
    elif all_[2] or all_[3]:
        status="ONE_EXPANSION_CLASS"
    else:
        status="NO_ELIGIBLE_DONOR"
    return dict(status=status,cells=cells,counts=all_)


def linked_pages(projected, marked, audit, budget, checkpoint):
    pages = following(projected)
    result = {}
    for p, rows in sorted(pages.items()):
        stock = defaultdict(list)
        for row in rows:
            stock[row[2]].append(row)
        by_shape = site.by_length(stock) if audit else previous.matching_index(stock)[0]
        options = {}
        records = result[p] = {}
        for r in rows:
            if r[0] not in marked:
                continue
            w = r[2]
            if w not in options:
                lookup = site.checked if audit else site.indexed
                options[w] = sorted(v for v,_ in lookup(w,by_shape))
            key = sha256(encode(r[0])).hexdigest()
            assert key not in records
            records[key] = row_counts(r,stock,options[w])
        checkpoint(dict(stage="HISTORICAL_PAGE",page=p,marked=len(records)))
    assert sum(map(len,result.values()))==len(marked)
    return result


def assessment(ledger, audit):
    status_counts = Counter()
    page_scores, rates = {}, {}
    fit_cases = inform_cases = inform_pages = common_mass = 0
    all_ = [0]*5
    scored_counts = [0,0]
    for p, book in sorted(ledger.items()):
        cases = []
        informative_page = False
        for r in book.values():
            status_counts[r["status"]] += 1
            for i,count in enumerate(r["counts"]):
                all_[i] += count
            if r["status"]!="MATCHED":
                assert not r["cells"]
                continue
            weights = 0
            observed = [F(),F()]
            informative = False
            for role,width,a,b in r["cells"]:
                assert role in (0,1) and width>0
                n = min(a[0],b[0])
                assert n>0 and all(0<=x[1]<=x[0] and 0<=x[2]<=x[0] for x in (a,b))
                weights += n
                total = a[0]+b[0]
                informative |= 0 < a[1]+b[1] < total
                for i,x in enumerate((a,b)):
                    scored_counts[i] += x[0]
                    observed[i] += F(n*x[1],x[0])
            common_mass += weights
            assert weights
            cases.append((observed[0]/weights,observed[1]/weights))
            informative_page |= informative
            inform_cases += int(informative)
        if cases:
            fit_cases += len(cases)
            a,b = [sum(x[i] for x in cases)/len(cases) for i in range(2)]
            page_scores[p] = native.pack(b-a)
            rates[p] = [float(a),float(b)]
            inform_pages += int(informative_page)
    n_pages = len(page_scores)
    support = dict(queries=fit_cases,pages=n_pages,informative_queries=inform_cases,
                   informative_pages=inform_pages,common_mass=common_mass,matched_donors=scored_counts)
    passed = fit_cases>=100 and n_pages>=25 and inform_cases>=50 and inform_pages>=15
    result = dict(status="UNASSESSABLE",counts=dict(status_counts),support=support | dict(passes=passed),
                  all_donor_counts=all_,page_rates=rates)
    if passed:
        effect = previous.roles.statistic(page_scores,2054000,audit,F(1,50))
        result.update(status=previous.edits.decision(effect),effect=effect)
    return result


def evaluate(raw, run_bytes, audit, budget, checkpoint, owned):
    projected, source = lineage.paired_runs(BytesIO(raw),BytesIO(run_bytes),audit,budget,not owned)
    marked = marked_queries(raw,audit,budget)
    if not owned:
        assert len(marked)==9231
    checkpoint(dict(stage="HISTORICAL_JOIN",runs=len(projected),pages=source["original_pages"],
                    marked=len(marked),counts=source["statuses"]))
    records = linked_pages(projected,marked,audit,budget,checkpoint)
    info = assessment(records,audit)
    return dict(outcome=info["status"],ledger=records,panel=info,source_counts=source["statuses"],
                runs=len(projected),protected_access=False)


def fixture():
    records,runs = [],[]
    for p in range(40):
        event = f"owned-page-{p}"
        for target,expansion,follow in (("abc","axyc","zy"),("abc","axyc","zy"),("abc","axyc","zy"),
                                        ("axyc","axyc","zy"),("attc","attc","zx"),
                                        ("abc","axyc",None),("auuc","auuc","wzx")):
            i = len(records)
            line = f"{event}:line{len(runs)}"
            if target=="abc":
                row = known.prior.example(event,line,i,["a","c"],[("b","xy")])
            else:
                row = previous.plain(event,line,i,target)
            assert row["facs"]==target and row["dipl"]==expansion
            records.append(row)
            ids = [row["record_id"]]
            if follow is not None:
                next_ = previous.plain(event,line,i+1,follow)
                records.append(next_)
                ids.append(next_["record_id"])
            runs.append(dict(run_id=f"run{len(runs)}",record_ids=ids,
                             page_event_path=event,line_event_path=line))
    return records,runs


def qualify():
    stock = {
        "axyc":[("1","A","axyc","axyc",0,"ly"),("2","B","axyc","axyc",0,None)],
        "attc":[("3","B","attc","attc",0,"xz"),("4","C","attc","attc",0,"xy")],
        "auuc":[("5","C","auuc","auuc",0,"zzx")],
    }
    actual = row_counts(("q","A","abc","axyc",0,"ay"),stock,tuple(stock))
    assert actual==dict(status="ONE_EXPANSION_CLASS",cells=[],counts=[1,1,3,0,0])
    row = row_counts(("q","D","abc","axyc",0,"ay"),stock,tuple(stock))
    assert row["status"]=="MATCHED" and row["cells"]==[[0,2,[2,1,0],[1,1,1]]]
    for reverse in (False,True):
        scores = {}
        for j in range(40):
            a,b = [2,1,0],[1,1,1]
            if reverse:
                a,b = [2,2,0],[1,0,1]
            q = {"status":"MATCHED","counts":[0,0,2,1,1],"cells":[[0,2,a,b]]}
            scores[str(j)] = {str(i):q for i in range(3)}
        for audit in (False,True):
            assert assessment(scores,audit)["status"]==("NEGATIVE" if reverse else "POSITIVE")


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
        assert result["outcome"]=="POSITIVE" and result["panel"]["counts"]=={"MATCHED":120,"NO_SUCCESSOR":40}
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(
            error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["paired conservative run geometry with barriers and exact two-file receipts",
            "same-line exclusion, terminal refusals, matched donor widths and signed fixed score",
            "literal expansion truth and source-blind selector compared against direct geometry"]))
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
