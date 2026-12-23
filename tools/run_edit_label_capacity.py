"""Prospective three-reading radius-one spelling capacity, on E2261 graph summaries."""
from pathlib import Path
import argparse, gzip, hashlib, json, subprocess, sys, time
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import edit_label_capacity as model
from tools.profile_cell_runner import install_guard
from scipy.optimize import milp  # import before file-scope guard
from scipy.sparse import coo_matrix

SOURCE = "results/E2261/producer_output.json.gz"
SOURCE_SHA = "e4ce7a0155cefc9c17128d39926d4a301f9eddc2f761993c127d7442a2b1d87e"
NAMES = ("ZL_EVA","IT_EVA","FG_FSG")
SPEC = "experiments/E2263_EDIT_LABEL_CAPACITY.md"


def encode(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def write(path,obj):
    with path.open("xb") as handle:
        handle.write(encode(obj))


def edges(case):
    rows=sorted((a,b,n) for c in case["components"] for a,b,n in c["edges"])
    assert len({(a,b) for a,b,_ in rows})==len(rows)==case["edges"]
    assert all(n>0 and len(a)+1==len(b) and model.near(a,b) for a,b,n in rows)
    assert sum(n for _,_,n in rows)==case["total"]
    return rows


def evaluate(panel, audit, progress):
    full=edges(panel["full"])
    words={w for a,b,_ in full for w in (a,b)}
    alphabet=set("".join(words))
    if audit:
        book=model.audit_labels(full,alphabet)
    else:
        balls={w:model.radius_one(w,alphabet) for w in words}
        book={w:set() for w in words}
        for a,b,_ in full:
            common=balls[a]&balls[b]
            book[a].update(common)
            book[b].update(common)
    results={}
    covers={}
    for rule in ("any","participant"):
        allowed=book if rule=="any" else {w:labels&words for w,labels in book.items()}
        cache={}
        tables={}
        cases={"FULL":panel["full"]}
        if rule=="any":
            cases.update(panel["deletions"])
        for group,case in cases.items():
            graph=edges(case)
            loss=0
            table={}
            for piece in model.parts(graph):
                if piece not in cache:
                    if audit:
                        cache[piece]=model.integer_program(piece,allowed)
                    else:
                        drop,assignment,_=model.component_optimum(piece,allowed)
                        cache[piece]=drop
                        tables[piece]=assignment
                loss+=cache[piece]
                if not audit:
                    table.update(tables[piece])
            if not audit:
                assert loss==sum(n for a,b,n in graph if table[a]!=table[b])
                assert all(model.near(w,y) and (rule=="any" or y in words) for w,y in table.items())
                covers[rule,group]=table
            results[rule,group]=dict(loss=loss,total=case["total"],strict_lower=case["lower"],strict_upper=case["upper"])
            progress(rule,group,loss,case["total"])
    return {r:{g:v for (k,g),v in results.items() if k==r} for r in ("any","participant")}, {r:{g:v for (k,g),v in covers.items() if k==r} for r in ("any","participant")}


def decide(out):
    scores=[case for view in out.values() for case in view["any"].values()]
    if all(10*c["loss"]<=c["total"] for c in scores):
        return "SINGLE_FULL_EDIT_RESTORES_NINETY"
    if all(10*c["loss"]>c["total"] for c in scores):
        return "SINGLE_FULL_EDIT_STILL_EXCLUDED"
    return "MIXED_OR_OMISSION_SENSITIVE"


def run(args):
    owned=args.owned is not None
    freeze=args.freeze
    if owned:
        assert args.owned in ("star","disjoint")
        base=ROOT/"results/preparation/20261123_edit_capacity"/args.owned
        source=base/"fixture.json.gz"
        expected=(base/"fixture.sha256").read_text().strip()
        assert expected!=SOURCE_SHA
        out=base/"out"
    else:
        assert freeze and subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for filename in (SPEC,"src/statistics/edit_label_capacity.py","tools/run_edit_label_capacity.py"):
            assert subprocess.check_output(["git","show",freeze+":"+filename])==(ROOT/filename).read_bytes()
        base=ROOT
        source=ROOT/SOURCE
        expected=SOURCE_SHA
        out=ROOT/"results/E2263"
    out.mkdir(parents=True,exist_ok=True)
    audit=args.phase=="auditor"
    started=time.monotonic()
    if audit:
        assert json.loads((out/"producer_receipt.json").read_bytes())["freeze"]==freeze
    admitted=set()
    install_guard(SPEC,out,admitted,set())
    write(out/(args.phase+"_started.json"),dict(freeze=freeze,source=source.relative_to(ROOT).as_posix(),sha256=expected))
    admitted.add(source)
    try:
        raw=source.read_bytes()
    finally:
        admitted.remove(source)
    assert hashlib.sha256(raw).hexdigest()==expected
    data=json.loads(gzip.decompress(raw))["result"]["matched"]
    assert set(data)==set(NAMES)
    aggregate={}
    assignments={}
    with (out/(args.phase+"_progress.jsonl")).open("xb") as log:
        for name in NAMES:
            panel=data[name]["dictionary"]
            if not owned:
                assert data[name]["records"]==647 and len(panel["deletions"])==43
                assert panel["full"]["total"]==dict(zip(NAMES,(354,372,392)))[name]
            def progress(rule,g,loss,total):
                log.write(encode([name,rule,g,loss,total])+b"\n")
                log.flush()
                if time.monotonic()-started>600:
                    raise TimeoutError("phase cap")
            aggregate[name],assignments[name]=evaluate(panel,audit,progress)
    if not audit:
        with (out/"producer_assignments.json.gz").open("xb") as handle:
            handle.write(gzip.compress(encode(assignments),mtime=0))
    output=dict(outcome=decide(aggregate),readings=aggregate)
    write(out/(args.phase+"_summary.json"),output)
    if audit:
        assert output==json.loads((out/"producer_summary.json").read_bytes())
    write(out/(args.phase+"_receipt.json"),dict(freeze=freeze,status="PASS",seconds=round(time.monotonic()-started,3),source_sha256=expected,output_sha256=hashlib.sha256(encode(output)).hexdigest(),outcome=output["outcome"]))
    print(args.phase,output["outcome"])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("--owned")
    parser.add_argument("--freeze",default="invented")
    run(parser.parse_args())
