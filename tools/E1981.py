"""Test final-width association in the same historical lines before and after expansion."""

from collections import Counter, defaultdict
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
from tools import E1973 as historical
from tools import E1980 as width

history = historical.history
base, page, encode, pairing = historical.base, historical.page, historical.encode, historical.pairing
SOURCE, FORMS = historical.SOURCE, historical.FORMS
OUT = "results/E1981"
REG = "data/metadata/E1981_registration.json"
PROTOCOL = "experiments/E1981_HISTORICAL_TERMINAL_WIDTH_PROTOCOL.md"
CODE = "tools/E1981.py"
EXPECTED = dict(accepted=59158, excluded=4068, unchanged=37883, marked_changed=21275)


def aligned_widths(row, audit):
    chunks, spans = row["outside_chunks"], row["spans"]
    assert len(chunks) == len(spans)+1
    kind = row["class"]
    assert kind in ("unchanged","marked_unchanged","marked_changed")
    assert bool(spans)==(kind!="unchanged")
    assert (row["facs"]!=row["dipl"])==(kind=="marked_changed")
    result = []
    for name in FORMS:
        marks = [s[name]["text"] for s in spans]
        assert all(marks)
        rebuilt, _ = history.historical.spans(chunks, marks, audit)
        assert rebuilt == row[name] and rebuilt and all(not 0xD800<=ord(c)<=0xDFFF for c in rebuilt)
        if audit:
            result.append(len(rebuilt))
        else:
            count = sum(map(len, chunks))+sum(map(len,marks))
            assert count==len(rebuilt)
            result.append(count)
    return tuple(result)


def source_lines(raw, audit, budget, owned):
    physical = defaultdict(lambda:defaultdict(list))
    counts, unassigned = Counter(), Counter()
    pages = defaultdict(Counter)
    dispositions = defaultdict(sha256)
    seen, previous = set(), -1
    for i,line in enumerate(raw.splitlines()):
        if i % 128 == 0:
            budget()
        row = json.loads(line)
        pid, lid = row["page_event_path"], row["line_event_path"]
        start, rid = row["byte_start"], row["record_id"]
        assert start > previous and rid not in seen
        seen.add(rid)
        previous = start
        page_key = pid or ""
        dispositions[page_key].update(line+b"\n")
        status = row["status"]
        counts[status] += 1
        pages[page_key][status] += 1
        widths = None
        changed = False
        if status == "accepted":
            assert pid and lid
            widths = aligned_widths(row,audit)
            changed = row["class"] == "marked_changed"
            counts[row["class"]] += 1
            pages[page_key][row["class"]] += 1
        else:
            assert status=="excluded" and row["reason"]
        if pid and lid:
            physical[pid][lid].append((rid,widths,changed))
        else:
            unassigned[status] += 1
    if not owned:
        assert dict(counts)==EXPECTED
        assert sum(x["accepted"]>0 for x in pages.values())==123
    lineage = dict(counts=dict(counts), unassigned=dict(unassigned),
                   pages={p:dict(status=dict(pages[p]),input_disposition_sha256=dispositions[p].hexdigest())
                          for p in sorted(pages)})
    assert sum(len(r) for b in physical.values() for r in b.values())+sum(unassigned.values())==len(seen)
    return physical, lineage


def groups(physical, audit, budget, checkpoint):
    result, pages = {}, {}
    changed_pages, support_pages = set(), set()
    support_lines = changed_lines = 0
    for name, lines in sorted(physical.items()):
        by_k = defaultdict(list)
        line_status, line_digests = Counter(), sha256()
        for lid, observations in sorted(lines.items()):
            ids, words, changed = zip(*observations, strict=True)
            status = "EXCLUDED_RECORD" if any(x is None for x in words) else "SHORT" if len(words)<4 else "ELIGIBLE"
            line_status[status] += 1
            line_digests.update(encode([lid,ids,status]))
            if status == "ELIGIBLE":
                by_k[len(words)].append((lid, words[1:], any(changed[1:])))
        strata, applicable = {}, []
        for k, recs in sorted(by_k.items()):
            names = [r[0] for r in recs]
            found = [width.OrdinalStock([tuple(w[j] for w in r[1]) for r in recs], audit)
                     for j in range(len(FORMS))]
            status = [x.eligible() for x in found]
            supported = all(x=="MOBILE" for x in status)
            changed_n = sum(r[2] for r in recs)
            strata[k] = dict(locus_sha256=sha256(encode(names)).hexdigest(), lines=len(recs),
                             accepted_changed_lines=changed_n, mobility=status, analyzed=supported,
                             forms={f:dict(expected=str(s.expected),parts=list(map(str,s.displacements)))
                                    for f,s in zip(FORMS,found,strict=True)})
            if supported:
                applicable.append(found)
                support_pages.add(name)
                support_lines += len(recs)
                changed_lines += changed_n
                if changed_n:
                    changed_pages.add(name)
        pages[name] = dict(line_dispositions=dict(line_status),line_inventory_sha256=line_digests.hexdigest(),
                           strata=strata)
        if applicable:
            result[name] = list(zip(*applicable,strict=True))
        budget()
        checkpoint(dict(stage="HISTORICAL_PAGE",page=name,strata=len(strata),mobile=len(applicable)))
    support = dict(lines=support_lines,pages=len(support_pages),
                   changed_lines=changed_lines,changed_pages=len(changed_pages),
                   passes=support_lines>=100 and len(support_pages)>=25,
                   expansion_passes=changed_lines>=100 and len(changed_pages)>=25)
    return result, pages, support


def inference(values, seed, audit):
    report = pairing.interval({k:float(v) for k,v in values.items()},seed,audit,.10)
    report.pop("passes")
    return report


def analyze(physical, audit, budget, checkpoint, draws=width.DRAWS):
    applicable, pages, support = groups(physical,audit,budget,checkpoint)
    result = dict(pages=pages,support=support)
    if not support["passes"]:
        return result | dict(outcome="UNASSESSABLE", expansion="UNASSESSABLE")
    forms, finals = {}, {}
    for j, name in enumerate(FORMS):
        seed = 1981000+100*j
        entries = {p:v[j] for p,v in applicable.items()}
        denominator = {p:sum(s.expected for s in cells) for p,cells in entries.items()}
        part = {}
        for i,k in enumerate(width.ENDPOINTS):
            values = {p:sum(s.displacements[i] for s in cells)/denominator[p] for p,cells in entries.items()}
            part[k] = dict(interval=inference(values,seed+(i+2)%3,audit),
                           page_effects={p:str(v) for p,v in values.items()})
            if k=="FINAL":
                finals[name] = values
                rank = width.conditional_rank(entries,denominator,k,seed+10,audit,budget,checkpoint,name,draws)
                part[k] |= dict(null=rank, lower=part[k]["interval"]["negative"] and F(rank["rank"])<=F(1,20))
        forms[name] = part
    before,after = (forms[f]["FINAL"]["lower"] for f in FORMS)
    outcome = ("LOWER_BOTH" if before and after else "FAC_ONLY_LOWER" if before else
               "DIPL_ONLY_LOWER" if after else "NO_ROBUST_LOWER")
    delta = {}
    expansion = "UNASSESSABLE"
    if support["expansion_passes"]:
        changes = {p:finals[FORMS[1]][p]-v for p,v in finals[FORMS[0]].items()}
        delta = inference(changes,1981200,audit)
        expansion = ("WEAKENS" if delta["positive"] else "STRENGTHENS" if delta["negative"] else
                     "EQUIVALENT" if delta["equivalent"] else "OPEN")
    return result | dict(outcome=outcome, expansion=expansion, paired_change=delta, forms=forms)


def evaluate(raw,audit,budget,checkpoint,owned):
    physical, lineage = source_lines(raw,audit,budget,owned)
    return analyze(physical,audit,budget,checkpoint) | dict(lineage=lineage,protected_access=False)


def fixture():
    make = historical.historical.previous.rec
    index = 0
    for j in range(27):
        pid = f"owned-page-{j}"
        for row in range(6):
            low = row%2==0
            for i,n in enumerate((4,2,1,9) if low else (4,8,7,1)):
                expanded = "e"*(2 if low else 18) if i==3 else None
                yield make(index,pid,row,"e"*n,expanded)
                index += 1
        yield make(index,pid,8,"ee")
        index += 1
        yield make(index,pid,8,"",excluded=True)
        index += 1


def qualify():
    data = b"".join(map(encode,fixture()))
    results = []
    for audit in (False,True):
        physical,lineage = source_lines(data,audit,lambda:None,True)
        result = analyze(physical,audit,lambda:None,lambda _:None,199)
        assert result["outcome"]=="FAC_ONLY_LOWER" and result["expansion"]=="WEAKENS"
        assert result["support"]["lines"]==result["support"]["changed_lines"]==162
        assert all(p["line_dispositions"]["EXCLUDED_RECORD"]==1 for p in result["pages"].values())
        results.append([result,lineage])
    assert results[0]==results[1]


def run_once(path,digest,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<240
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
        assert result['outcome']=='FAC_ONLY_LOWER' and result['expansion']=='WEAKENS'
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["paired marker projection","whole archive line eligibility",
                "planted historical compensation and expansion shift","both complete invented paths"]))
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
