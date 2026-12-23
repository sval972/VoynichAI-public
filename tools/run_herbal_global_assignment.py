"""One-pass assignment of already sealed fitting-only title and body derivatives."""
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import herbal_global_assignment as study
from tools.run_herbal_title_recovery import BODY,install_guard,encode,write
from src.statistics.herbal_title_recovery import windows

SPEC="experiments/E2353_HERBAL_GLOBAL_ASSIGNMENT.md"
TITLE=("results/E2352/producer_heading_receipts.json.gz","338ae04006ec96bda4846b0b806a975d8fdd73a27a6d155d47bbcd1fbd5d634f")


def run(phase,freeze):
    assert phase in ("producer","auditor")
    for f in (SPEC,"tools/run_herbal_global_assignment.py","tools/run_herbal_title_recovery.py",
              "src/statistics/herbal_global_assignment.py","src/statistics/herbal_title_recovery.py",
              "src/statistics/marked_line_cutoffs.py","src/statistics/expansion_endpoint_codes.py",
              "tools/profile_cell_runner.py","tools/run_triple_rank_substitutions.py"):
        assert (ROOT/f).read_bytes()==subprocess.check_output(["git","show",freeze+":"+f])
    audit=phase=="auditor"
    out=ROOT/"results/E2353"
    out.mkdir(exist_ok=True)
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    start=time.monotonic()
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    with (out/(phase+"_passes.jsonl")).open("xb") as journal:
        def admit(pair):
            f,h=pair
            journal.write(encode([f,h])+b"\n")
            journal.flush()
            path=ROOT/f
            allowed.add(path)
            try:raw=path.read_bytes()
            finally:allowed.remove(path)
            assert hashlib.sha256(raw).hexdigest()==h
            return gzip.decompress(raw)
        hdr=json.loads(admit(TITLE))
        headings={g:r["words"] for g,r in hdr.items()}
        bodies=defaultdict(list)
        for line in admit(BODY).splitlines():
            r=json.loads(line)
            assert r["language"]=="EN" and r["usage"]=="fit" and r["group"] in headings
            bodies[r["group"]].extend(s["target"] for s in r["spans"] if s["kind"]=="word" and s["eligible"])
    q=windows(bodies)
    assert len(headings)==196 and len(q)==189 and sum(map(len,bodies.values()))==75618
    panels=study.graphs(q,headings,audit)
    result={}
    for panel,graph in panels.items():
        result[panel],proof=study.measures(graph,audit)
        body=encode(dict(candidates={g:sorted(v) for g,v in graph.items()},certificates=proof))
        with (out/(phase+"_"+panel+".json.gz")).open("xb") as f:f.write(gzip.compress(body,mtime=0))
        if audit:assert body==gzip.decompress((out/("producer_"+panel+".json.gz")).read_bytes())
        if time.monotonic()-start>300:raise TimeoutError("phase cap")
    write(out/(phase+"_summary.json"),result)
    if audit:assert (out/"producer_summary.json").read_bytes()==encode(result)
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=hashlib.sha256(encode(result)).hexdigest(),
                                          seconds=round(time.monotonic()-start,2)))


if __name__=="__main__":run(*sys.argv[1:])
