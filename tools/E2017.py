"""Apply actual marked abbreviation expansions to known reflowed lines."""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1940 as owned_words, E1981 as audit_history, E2015 as wrap, E2016 as sharing

base, page, encode = audit_history.base, audit_history.page, audit_history.encode
history = audit_history.history
SOURCE = audit_history.SOURCE
OUT = "results/E2017"
REG = "data/metadata/E2017_registration.json"
PROTOCOL = "experiments/E2017_HISTORICAL_WRAP_INTERVENTION_PROTOCOL.md"
CODE = "tools/E2017.py"
CHUNK = 36


def project(raw, audit, budget, owned):
    pages = defaultdict(lambda: defaultdict(list))
    counts = Counter()
    missing = Counter()
    seen = set()
    prior = -1
    for i, content in enumerate(raw.splitlines()):
        if i % 128 == 0:
            budget()
        row = json.loads(content)
        rid = row["record_id"]
        offset = row["byte_start"]
        page_id, line = row["page_event_path"], row["line_event_path"]
        assert rid not in seen and offset > prior
        prior = offset
        seen.add(rid)
        status = row["status"]
        counts[status] += 1
        if status == "accepted":
            assert page_id and line
            names = ("facs", "dipl")
            audit_history.aligned_widths(row,audit)
            forms = tuple(row[name] for name in names)
            counts[row["class"]] += 1
        else:
            assert status == "excluded" and row["reason"]
            forms = None
        if page_id and line:
            pages[page_id][line].append((rid,forms))
        else:
            missing[status] += 1
    if not owned:
        assert dict(counts) == audit_history.EXPECTED
    capture = {}
    for page_id, lines in pages.items():
        words, disposition, discarded = [], Counter(), 0
        for line, rows in lines.items():
            if any(forms is None for _,forms in rows):
                disposition["HAS_EXCLUDED_RECORD"] += 1
                discarded += len(rows)
            elif len(rows)<4:
                disposition["SHORT_LINE"] += 1
                discarded += len(rows)
            else:
                disposition["COMPLETE_ARCHIVE_LINE"] += 1
                words.extend(rows)
        capture[page_id] = dict(words=words, line_events=dict(disposition), discarded_records=discarded)
    return capture, dict(record_counts=dict(counts),unassigned_records=dict(missing))


def capacity(words):
    lengths=[len(w) for w in words]
    return max(max(lengths),(4*sum(lengths)+len(lengths)-1)//len(lengths)+3)


def reflow(words, cap, audit):
    lengths=[len(w) for w in words]
    assert lengths and min(lengths)>0 and max(lengths)<=cap
    spans=[]
    start=0
    if audit:
        prefix = list(accumulate((n+1 for n in lengths),initial=0))
        while start<len(words):
            end = bisect_right(prefix,prefix[start]+cap+1,start+1)-1
            assert end>start
            spans.append([start,end])
            start=end
    else:
        occupied=0
        for i,n in enumerate(lengths):
            if occupied and occupied+1+n>cap:
                spans.append([start,i])
                start=i
                occupied=0
            occupied += n+bool(occupied)
        spans.append([start,len(words)])
    occupied=[sum(len(w) for w in words[a:b])+b-a-1 for a,b in spans]
    assert all(n<=cap for n in occupied)
    assert all(n+1+len(words[b])>cap for n,(_,b) in zip(occupied[:-1],spans[:-1],strict=True))
    return spans


def extents(words, spans):
    fitted = [sum(len(w) for w in words[a:b])+b-a-1 for a,b in spans]
    over = [n+1+len(words[b]) for n,(_,b) in zip(fitted[:-1],spans[:-1],strict=True)]
    return [fitted,over]


def chunk_panel(page_id, index, rows, audit, budget, proof_sink):
    records, words = zip(*rows, strict=True)
    fac, dipl = zip(*words, strict=True)
    cap = capacity(fac)
    spans = reflow(fac,cap,audit)
    ref_cap = capacity(dipl)
    ref_spans = reflow(dipl,ref_cap,audit)
    paired = sum(a!=b for a,b in words)
    identity = sha256(encode(records)).hexdigest()
    desc = dict(index=index, record_sha=identity, changes=paired,
                known_cap=cap, known_cuts=spans, reflow_cap=ref_cap, reflow_cuts=ref_spans,
                known_extents=extents(fac,spans), reflow_extents=extents(dipl,ref_spans),
                checked=len(spans)>=2)
    if len(spans)<2:
        return desc
    trained = [dict(tokens=fac[a:b]) for a,b in spans]
    _, fit, overflow = wrap.counts(trained,"TYPED",audit)
    assert max(map(sum,fit))<=cap and min(map(sum,overflow))>cap
    eval_rows = [dict(tokens=dipl[a:b]) for a,b in spans]
    alphabet, fit, overflow = wrap.counts(eval_rows,"TYPED",audit)
    works, uniform, certificate = wrap.decide(fit,overflow,audit,budget)
    assert works or paired
    proof_sink(dict(page=page_id,index=index,feasible=works,certificate=wrap.serialize(certificate)))
    return desc | dict(alphabet=alphabet,fits=fit,overflows=overflow,
                       feasible=works,uniform_feasible=uniform)


def shared_pair(page_id, chunks, audit, budget, proof_sink):
    selected = [c for c in chunks if c["checked"]][:2]
    if len(selected)<2:
        return dict(status="INSUFFICIENT_PAIR")
    ids=[c["index"] for c in selected]
    changes=sum(c["changes"] for c in selected)
    if not all(c["feasible"] for c in selected):
        return dict(status="LOCAL_FAILURE",chunks=ids,changed=changes)
    fake=[dict(chain=[f"chunk{c['index']}.{i}" for i in range(len(c["fits"]))],
               representations={"DIPL":c}) for c in selected]
    symbols, aligned = sharing.fit_and_overflow(fake,"DIPL",audit)
    panels=list(aligned.values())
    solve = sharing.solve_capacity if audit else sharing.solve_active
    works, cert = solve(panels,len(symbols),budget)
    sharing.verify_proof(panels,len(symbols),works,cert)
    assert works or changes
    proof_sink(dict(page=page_id,shared_chunks=ids,feasible=works,
                    certificate=wrap.serialize(cert)))
    return dict(status="SHARED_SURVIVES" if works else "SHARED_ONLY_FAILURE",chunks=ids,changed=changes)


def analyze(data,audit,budget,checkpoint,owned,proof_sink):
    page_rows, identity = project(data,audit,budget,owned)
    out={}
    support = Counter()
    by_page = {}
    pair_count=Counter()
    for p in sorted(page_rows):
        blocks = page_rows[p]
        records = blocks.pop("words")
        limit=len(records)//CHUNK*CHUNK
        chunks=[chunk_panel(p,i//CHUNK,records[i:i+CHUNK],audit,budget,proof_sink)
                for i in range(0,limit,CHUNK)]
        tail=records[limit:]
        paired=shared_pair(p,chunks,audit,budget,proof_sink)
        pair_count[paired["status"]]+=1
        informative=[c for c in chunks if c["checked"] and c["changes"]]
        failures=sum(not c["feasible"] for c in informative)
        if informative:
            by_page[p] = failures/len(informative)
        support.update(dict(chunks=len(chunks),qualified=sum(c["checked"] for c in chunks),informative=len(informative),
                            failures=failures,tail=len(tail),pages=bool(informative)))
        out[p]=blocks | dict(chunks=chunks,tail_count=len(tail),
                            tail_record_sha=sha256(encode([rid for rid,_ in tail])).hexdigest(),paired=paired)
        checkpoint(dict(page=p,known_chunks=len(chunks),eligible=len(informative),pair_status=paired["status"]))
        budget()
    support=dict(support,passes=support["informative"]>=100 and support["pages"]>=25)
    result=dict(ledger=out,support=support,identity=identity,protected_access=False,
                paired_counts=pair_count,outcome="UNASSESSABLE")
    if support["passes"]:
        effect=wrap.inference.interval(by_page,2017000,audit,.05)
        outcome = "EXPANSION_CAN_HIDE_WRAP" if effect["positive"] else (
            "OPEN" if support["failures"] else "ZERO_IN_SCOPE")
        result.update(outcome=outcome,effect=effect)
    return result


def fixture():
    make = owned_words.rec
    record = 0
    for p in range(40):
        pid = "owned-page-"+str(p)
        for index in range(3*CHUNK):
            slot=index%CHUNK
            fac="aaa" if slot<18 else "a"
            changed=("a"*(18 if p%2==0 else 2)) if slot==18 else None
            yield make(record,pid,index//6,fac,changed)
            record+=1
        for _ in range(4):
            yield make(record,pid,18,"a")
            record+=1
        yield make(record,pid,19,"a")
        record+=1
        yield make(record,pid,20,"",excluded=True)
        record+=1


def qualify():
    def quiet():
        return
    page_id = "known-layout"
    fac = ["aaa"]*18+["a"]*18
    assert capacity(fac)==11
    cut = [[0,3],[3,6],[6,9],[9,12],[12,15],[15,18],[18,24],[24,30],[30,36]]
    for audit in (False,True):
        assert reflow(fac,11,audit)==cut
        for extent,expected in ((1,True),(2,True),(18,False)):
            d = fac.copy()
            d[18] = "a"*extent
            rows = [(str(i),(a,b)) for i,(a,b) in enumerate(zip(fac,d,strict=True))]
            piece = chunk_panel(page_id,0,rows,audit,quiet,lambda record:None)
            assert piece["checked"] and piece["feasible"]==expected
        diverse = ["chau"+chr(0x100+i)+"es" for i in range(CHUNK)]
        rows = [(str(i),(a,b)) for i,(a,b) in enumerate(zip(diverse,diverse,strict=True))]
        diverse_panel=chunk_panel(page_id,0,rows,audit,quiet,lambda record:None)
        assert diverse_panel["checked"] and diverse_panel["feasible"]
    sample = b"".join(map(encode,fixture()))
    for audit in (False,True):
        pages, identity = project(sample,audit,quiet,True)
        assert len(pages)==40 and identity["record_counts"]["excluded"]==40
        assert all(len(p["words"])==112 and p["discarded_records"]==2 and
                   p["line_events"]["COMPLETE_ARCHIVE_LINE"]==19 for p in pages.values())


def run_once(path,digest,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<600
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress, (
             ROOT/out/f"{phase}_proofs.jsonl").open("xb") as proofs:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(path=path,sha256=digest,
                       role="DERIVED_E013_PAIRED_HISTORICAL"))
            consumed.append(path)
            raw=history.historical.historical.read(path,digest)
            def proof_sink(record):
                proofs.write(encode(record))
                proofs.flush()
                assert proofs.tell()<4*1024**2
            result=analyze(raw,audit,budget,checkpoint,owned,proof_sink)
        budget()
        assert len(encode(result))<4*1024**2
        base.write(f"{out}/{phase}_proof_receipt.json",
                   dict(sha256=base.sha(f"{out}/{phase}_proofs.jsonl"),freeze=freeze))
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",
            dict(freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
                 remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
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
        assert result["outcome"]=="EXPANSION_CAN_HIDE_WRAP" and result["support"]["failures"]==60
        assert result["support"]["informative"]==120 and result["support"]["pages"]==40
        assert result["paired_counts"]==dict(LOCAL_FAILURE=20,SHARED_SURVIVES=20)
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["paired marker projection and complete original line eligibility",
                "independent fixed known reflow", "planted exact expansion failures and stable controls",
                "aligned shared pairs in two complete invented flows"]))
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
