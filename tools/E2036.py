"""Check what cross-line replacement relatives reveal in known paired writing."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1792 as historical, E2031 as replacement

base, page, encode = historical.base,historical.page,historical.encode
ref, roles, spans = replacement.ref,replacement.roles,replacement.spans
control,SOURCE = historical.control,historical.SOURCE
OUT = "results/E2036"
REG = "data/metadata/E2036_registration.json"
PROTOCOL = "experiments/E2036_HISTORICAL_REPLACEMENT_IDENTITY_PROTOCOL.md"
CODE = "tools/E2036.py"
HARD_SECONDS = 100
OPERATIONS = ("SUB","INSERT","REPLACE")
TARGETS = ("INSERT","REPLACE")


@cache
def direct_relation(a,b):
    if len(a)==len(b):
        return "SUB" if sum(x!=y for x,y in zip(a,b,strict=True))==1 else None
    short,longer = (a,b) if len(a)<len(b) else (b,a)
    n = len(short)
    if len(longer)!=n+1:
        return None
    if any(short == longer[:j]+longer[j+1:] for j in range(n+1)):
        return "INSERT"
    if n>=2 and any(short[:j]==longer[:j] and short[j+1:]==longer[j+2:] for j in range(n)):
        return "REPLACE"
    return None


def grouped(frame, budget):
    inventory = defaultdict(lambda: defaultdict(Counter))
    for locus, (a,b) in frame:
        inventory[a][locus][b] += 1
    words = sorted(inventory)
    old = ref.Graph(words,False)
    graph = spans.new_graph(old,words,{w:tuple(w) for w in words},False,budget)
    totals = {w:sum(lines.values(),Counter()) for w,lines in inventory.items()}
    observed = defaultdict(lambda: defaultdict(lambda:[0,0,0]))
    for mode,edges in zip(OPERATIONS,graph.edges,strict=True):
        for a,b in edges:
            al,bl = inventory[a],inventory[b]
            left,right = totals[a],totals[b]
            shared = al.keys() & bl.keys()
            hits = left.total()*right.total()-sum(al[i].total()*bl[i].total() for i in shared)
            unchanged = left[a]*right[b]-sum(al[i][a]*bl[i][b] for i in shared)
            same = sum(n*right[w] for w,n in left.items())-sum(
                sum(n*bl[i][w] for w,n in al[i].items()) for i in shared)
            shape = tuple(sorted((len(a),len(b))))
            row = observed[mode][shape]
            row[0] += hits
            row[1] += hits-unchanged
            row[2] += same
    return observed


def enumerated(frame,budget):
    rows = defaultdict(lambda: defaultdict(lambda:[0,0,0]))
    for i,z in enumerate(combinations(frame,2)):
        if i%8192==0:
            budget()
        (la,(a,x)),(lb,(b,y)) = z
        if la==lb:
            continue
        mode = direct_relation(a,b)
        if mode is None:
            continue
        row = rows[mode][tuple(sorted((len(a),len(b))))]
        row[0] += 1
        row[1] += int(a!=x or b!=y)
        row[2] += int(x==y)
    direct_relation.cache_clear()
    return rows


def observe(rows,audit,budget):
    frame = [(r["locus"],tuple(r["words"])) for r in rows]
    sizes = Counter(l for l,_ in frame)
    n = (len(frame)**2-sum(x*x for x in sizes.values()))//2
    expanded = [w[1] for _,w in frame]
    observed = enumerated(frame,budget) if audit else grouped(frame,budget)
    # Check the existing ordinary one-edit totals in both aligned forms.
    if audit:
        expanded_near = sum(direct_relation(expanded[i],expanded[j]) in ("SUB","INSERT")
                            for i,j in combinations(range(len(frame)),2) if frame[i][0]!=frame[j][0])
        direct_relation.cache_clear()
    else:
        expanded_frame = [(l,(w,w)) for (l,_),w in zip(frame,expanded,strict=True)]
        checked = grouped(expanded_frame,budget)
        expanded_near = sum(r[0] for k in ("SUB","INSERT") for r in checked[k].values())
    result = {m:[[*k,*r] for k,r in sorted(observed[m].items()) if r[0]] for m in OPERATIONS}
    assert all(0<=same<=marked<=all_<=n for tab in result.values() for _,_,all_,marked,same in tab)
    return dict(words=len(frame),lines=len(sizes),pairs=n,expanded_near=expanded_near,counts=result,
                id_sha=sha256(encode([r["id"] for r in rows])).hexdigest())


def table(ledger,audit):
    main_rows, matched_rows = {},{}
    for p,d in ledger.items():
        attempts = {m:{(lo,hi):(nt,changed,same) for lo,hi,nt,changed,same in d["counts"][m]} for m in TARGETS}
        rep = [r for r in attempts["REPLACE"].values() if r[1]]
        if rep:
            main_rows[p] = dict(marked=sum(r[1] for r in rep),same=sum(r[2] for r in rep))
        comparisons = []
        for shape in sorted(attempts["REPLACE"].keys() & attempts["INSERT"].keys()):
            (_,a,aa),(_,b,bb) = (attempts[m][shape] for m in ("REPLACE","INSERT"))
            if a and b:
                comparisons.append((min(a,b), Fraction(aa,a)-Fraction(bb,b)))
        if comparisons:
            w=sum(z[0] for z in comparisons)
            matched_rows[p]=dict(weight=w,shape_cells=len(comparisons),
                                 difference=str(sum(k*d for k,d in comparisons)/w))
    focus = dict(pairs=sum(r["marked"] for r in main_rows.values()),pages=len(main_rows),
                 same=sum(r["same"] for r in main_rows.values()))
    compare = dict(pairs=sum(r["weight"] for r in matched_rows.values()),pages=len(matched_rows),
                   cells=sum(r["shape_cells"] for r in matched_rows.values()))
    focus["passes"] = focus["pairs"]>=100 and focus["pages"]>=20
    compare["passes"] = compare["pairs"]>=75 and compare["pages"]>=15
    results = dict(primary=dict(support=focus,groups=main_rows,decision="UNASSESSABLE"),
                   comparison=dict(support=compare,groups=matched_rows,decision="UNASSESSABLE"))
    if focus["passes"]:
        values = {p:[Fraction(r["same"],r["marked"])-Fraction(1,2)]*2 for p,r in main_rows.items()}
        d = roles.statistic(values,2036000,audit,0)
        verdict = ("SAME_MAJORITY" if d["positive"] else
                   "DISTINCT_MAJORITY" if d["negative"] else "OPEN")
        results["primary"].update(decision=verdict,half_centered_effect=d)
    if compare["passes"]:
        values = {p:[Fraction(r["difference"])]*2 for p,r in matched_rows.items()}
        d = roles.statistic(values,2036001,audit,Fraction(1,20))
        results["comparison"].update(decision=replacement.decision(d),effect=d)
    return results


def evaluate(raw,audit,budget,checkpoint,owned):
    records,lineage = control.paired_history(raw,audit,budget,owned)
    pages = defaultdict(list)
    for row in records:
        pages[row["page"]].append(row)
    ledger = {}
    for p,rows in sorted(pages.items()):
        budget()
        ledger[p] = observe(rows,audit,budget)
        checkpoint(dict(stage="HISTORICAL_PAGE",page=p,words=len(rows),pairs=ledger[p]["pairs"]))
    words = sum(p["words"] for p in ledger.values())
    pairs = sum(p["pairs"] for p in ledger.values())
    ordinary = [sum(r[2] for p in ledger.values() for m in ("SUB","INSERT") for r in p["counts"][m]),
                sum(p["expanded_near"] for p in ledger.values())]
    if not owned:
        assert (len(ledger),words,pairs,ordinary)==(123,20050,1606493,[3833,3402])
    result = table(ledger,audit)
    return dict(outcome=result["primary"]["decision"],ledger=ledger,counts=dict(words=words,pairs=pairs,
        ordinary=ordinary),analysis=result,lineage=lineage,protected_access=False)


def qualify():
    assert direct_relation("abcdx","abcefx")=="REPLACE"
    assert direct_relation("abcdx","abcdqx")=="INSERT"
    assert direct_relation("abcdx","abyqzc") is None
    sample = [
        dict(id=i,locus=loc,words=[a,b])
        for i,(loc,a,b) in enumerate((("a","abcdx","abcmnx"),("b","abcefx","abcmnx"),
             ("a","abcefx","abcznx"),("b","abcdqx","abcdzx")))]
    for audit in (False,True):
        z=observe(sample,audit,lambda:None)
        assert z["counts"]["REPLACE"]==[[5,6,1,1,1]]
        assert z["counts"]["INSERT"]==[[5,6,1,1,0]]
        full=table({f"p_{i}":z for i in range(100)},audit)
        assert full["primary"]["decision"]=="SAME_MAJORITY"
        assert full["comparison"]["decision"]=="POSITIVE"
        decoy=observe([x | ({"words":["abcefx","abcnpx"]} if x["id"]==1 else {}) for x in sample],
                      audit,lambda:None)
        bad=table({f"p_{i}":decoy for i in range(100)},audit)
        assert bad["primary"]["decision"]=="DISTINCT_MAJORITY"
        assert bad["comparison"]["decision"]=="EQUIVALENT"
        assert table(dict(only=z),audit)["primary"]["decision"]=="UNASSESSABLE"


def fixture():
    from tools.E2027 import example

    offset=0
    for p in range(30):
        page_name=f"owned-{p:02d}"
        for line in range(6):
            locus=f"owned-line-{line:02d}"
            yield dict(record_id=f"owned-{offset}",byte_start=offset,page_event_path=page_name,
                       line_event_path=locus,status="accepted", **{"class":"unchanged"},
                       facs="xxxxx",dipl="xxxxx",outside_chunks=["xxxxx"],spans=[])
            offset+=1
            for j in range(6):
                if line % 2 == 0:
                    chunks,pair=["abc","x"],("d","mn")
                elif j < 3:
                    chunks,pair=["abc","x"],("ef","mn")
                else:
                    chunks,pair=["abcd","x"],("q","z")
                yield example(page_name,locus,offset,chunks,[pair])
                offset+=1


def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


def run_once(path, digest, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        if peak>=768*1024**2 or time.monotonic()-start>=HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(
                path=path,sha256=digest,role="DERIVED_E013_PAIRED_ONLY"))
            consumed.append(path)
            raw=control.historical.historical.read(path,digest)
            result=evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(historical_payload_reads=0))
    try:
        qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row in fixture():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        data=base.readgz(out+"/producer.json.gz")
        assert data["outcome"]=="SAME_MAJORITY"
        assert data["analysis"]["comparison"]["decision"]=="POSITIVE"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),historical_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        complete=receipt,checks=["same and distinct expanded spellings, support and rejection",
                                "whole source reconstruction, two inventoried and enumerated phases",
                                "real producer completion receipt"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    path,digest=next(iter(SOURCE.items()))
    if audit:
        verify_producer_receipt(OUT,freeze,path)
    result=run_once(path,digest,OUT,audit,freeze)
    print(json.dumps(result))


if __name__=="__main__":
    main()
