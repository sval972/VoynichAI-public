"""Released E2389 types only. Run with python -m tools.margin_study [audit]."""
from pathlib import Path
import gzip
import json
import os
import sqlite3
import subprocess
import sys

from tools.margin_release import authorize, digest
from tools.stock_margin import exchange, fixed_cut, layers, lower_witness, path_count, universal
from tools.stock_margin_check import check_lower, check_universal, graph_counts
from tools.stock_r02_proof import canonical, expansion
from tools.stock_r02_run import serial
from tools.three_stock_bounds import product_lower

OUT = Path("results/E2391")
SOURCE = Path("results/E2389/r02")
NAMES = ("agreed_raw","agreed_compound")
STEPS = ("graph","239101","239102","239103","239104")
BYTE_LIMIT = 12 * 1024**2


def source():
    evidence = json.loads((SOURCE/"evidence.json").read_bytes())
    path = SOURCE/"ledger.sqlite"
    assert digest(path.read_bytes()) == evidence["files"][path.name]
    data = {}
    with sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        for name in NAMES:
            (blob,), = db.execute("SELECT certificate FROM attempts WHERE panel=? AND state='done'",(name,))
            assert digest(blob) == evidence["panels"][name]["certificate_sha256"]
            c = json.loads(gzip.decompress(blob))
            assert c["binding"]["panel"] == name and len(set(c["words"])) == len(c["words"]) == 1733
            data[name] = c
    assert set(map(expansion,data[NAMES[1]]["words"])) == set(data[NAMES[0]]["words"])
    return data


def original_stocks(data,name):
    compound = data[NAMES[1]]["stocks"]
    return [[expansion(p) for p in role] for role in compound] if name==NAMES[0] else compound


def propose(data,name,step):
    words = data[name]["words"]
    if step == "graph":
        graph = layers(words)
        count = {n:path_count(g) for n,g in graph.items()}
        fixed = fixed_cut(graph)
        current = original_stocks(data,name)
        choices = [s for s in (current,fixed) if s and max(map(len,s))<=103 and universal(graph,s)]
        return dict(paths=count, fixed=fixed, passing=choices)
    candidate, switches = exchange(words,int(step))
    if set(candidate)==set(words):
        return dict(unchanged=True,switches=switches)
    return dict(candidate=candidate,switches=switches,**lower_witness(candidate,180))


def check_fixed(words, stocks):
    # Check every admitted substring against the supplied role dictionary.
    # The set of successors is read independently from the original strings.
    for length in sorted(set(map(len,words))):
        panel = [w for w in words if len(w)==length]
        cuts = (0,length//3,(2*length+1)//3,length)
        for role,(i,j) in enumerate(zip(cuts,cuts[1:])):
            partial = {""}
            for pos in range(i,j):
                pairs = {(w[pos-1] if pos>i else "",w[pos]) for w in panel}
                partial = {p+b for p in partial for a,b in pairs if p[-1:]==a}
            assert partial <= set(stocks[role])


def audit_panel(words,name,results):
    lb = 66 if name==NAMES[0] else 67
    counts = graph_counts(words)
    total = sum(counts.values())
    # Across the graph universe, put whole words into three balanced stocks
    # and allow the empty string in each if needed.
    upper = (total+2)//3+1
    a = False
    distinct = []
    for step,r in results.items():
        if step=="graph":
            assert {int(n):v for n,v in r["paths"].items()}==counts
            if r["fixed"]:
                check_fixed(words,r["fixed"])
                upper = min(upper,max(map(len,r["fixed"])))
                if max(map(len,r["fixed"])) <= 103:
                    assert check_universal(words,r["fixed"])
                    a = True
            for stock in r["passing"]:
                assert check_universal(words,stock)
                a = True
                upper = min(upper,max(map(len,stock)))
        elif r.get("unchanged"):
            assert set(exchange(words,int(step))[0])==set(words)
        else:
            check_lower(words,r["candidate"],r)
            distinct.append([step,r["lower"],len(set(r["candidate"])-set(words))])
    best = max([lb]+[row[1] for row in distinct])
    g_lo = max(best,product_lower(total))
    exact_upper = min(upper,579)  # ceil(1733/3)+1
    assert best <= exact_upper and g_lo <= upper
    assert not (a and best>103)
    return dict(paths=total,path_counts=counts,graph_width=[g_lo,upper],
                maximum_exact_margin_width=[best,exact_upper],alternatives=distinct,
                proof_A=a,proof_B=any(row[1]>103 for row in distinct))


def write(path,raw):
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())


def main(audit):
    release = authorize()
    data = source()
    OUT.mkdir(exist_ok=True)
    with serial(OUT/"run.lock"):
        report = {}
        for name in NAMES:
            completed = {}
            statuses = {}
            for step in STEPS:
                prefix = OUT/(name+"-"+step)
                start, end, output = [prefix.with_suffix(ext) for ext in (".start",".done",".gz")]
                binding = canonical([release,name,step])
                if not start.exists():
                    assert not audit and not end.exists() and not output.exists()
                    write(start,binding)
                    try:
                        subprocess.run([sys.executable,"-m","tools.margin_study","child",name,step],
                                       timeout=150,check=True)
                    except subprocess.TimeoutExpired:
                        write(end,canonical({"state":"time cap"}))
                assert start.read_bytes()==binding
                if not end.exists():
                    raise RuntimeError("Interrupted or faulty step; preserve files for diagnosis")
                final = json.loads(end.read_bytes())
                statuses[step]=final["state"]
                if final["state"]=="complete":
                    raw=output.read_bytes()
                    assert digest(raw)==final["sha256"] and len(raw)<=BYTE_LIMIT
                    obj=json.loads(gzip.decompress(raw))
                    assert obj["binding"]==digest(binding)
                    completed[step]=obj["result"]
                else:
                    assert final["state"] in ("time cap","byte cap")
            report[name] = dict(**audit_panel(data[name]["words"],name,completed),steps=statuses)
        raw=canonical(report)+b"\n"
        if audit or (OUT/"result.json").exists():
            assert (OUT/"result.json").read_bytes()==raw
        else:
            write(OUT/"result.json",raw)
        print(raw.decode())


if __name__=="__main__":
    args = sys.argv[1:]
    if len(args)==3 and args[0]=="child":
        _,name,step=args
        assert name in NAMES and step in STEPS
        binding=canonical([authorize(),name,step])
        prefix=OUT/(name+"-"+step)
        assert prefix.with_suffix(".start").read_bytes()==binding
        assert not prefix.with_suffix(".done").exists()
        result=propose(source(),name,step)
        raw=gzip.compress(canonical(dict(binding=digest(binding),result=result)),mtime=0)
        if len(raw)<=BYTE_LIMIT:
            write(prefix.with_suffix(".gz"),raw)
            end=dict(state="complete",sha256=digest(raw))
        else:
            end=dict(state="byte cap")
        write(prefix.with_suffix(".done"),canonical(end))
    else:
        assert args in ([],["audit"])
        main(bool(args))
