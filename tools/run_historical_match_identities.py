"""Single historical archive admission for documented written-match calibration."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import historical_match_identities as study
from tools.profile_cell_runner import install_guard
from tools.run_triple_rank_substitutions import write, encode

SPEC="experiments/E2329_HISTORICAL_MATCH_IDENTITIES.md"
SOURCE="data/processed/E013/v1/aligned_records.jsonl.gz"
SOURCE_HASH="3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d"


def run(phase,freeze):
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    for path in (SPEC,"tools/run_historical_match_identities.py","src/statistics/historical_match_identities.py",
                 "src/statistics/adjacent_line_inheritance.py","tools/profile_cell_runner.py","tools/run_triple_rank_substitutions.py"):
        assert (ROOT/path).read_bytes()==subprocess.check_output(["git","show",freeze+":"+path])
    out=ROOT/"results/E2329"
    out.mkdir(exist_ok=True)
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    assert not list(out.glob("*failure.json"))
    audit=phase=="auditor"
    if audit:
        parent=json.loads((out/"producer_receipt.json").read_bytes())
        assert parent["freeze"]==freeze
    start=time.monotonic()
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    try:
        path=ROOT/SOURCE
        write(out/(phase+"_admission.json"),dict(path=SOURCE,role="PAIRED_HISTORICAL_E013",sha256=SOURCE_HASH))
        allowed.add(path)
        try:
            raw=path.read_bytes()
        finally:
            allowed.remove(path)
        assert hashlib.sha256(raw).hexdigest()==SOURCE_HASH
        pages,status=study.project(gzip.decompress(raw).splitlines(),audit)
        assert status==dict(accepted=59158,excluded=4068,unchanged=37883,marked_changed=21275)
        results={}
        with (out/(phase+"_pages.jsonl")).open("xb") as f:
            for p,lines in pages.items():
                results[p]=study.page_result(lines,audit)
                f.write(encode([p,results[p]])+b"\n")
                f.flush()
                assert time.monotonic()-start<300
        summary=study.summarize(results)
        output=dict(status=dict(status),pages=len(pages),summary=summary,
                    page_commitment=hashlib.sha256(encode(results)).hexdigest())
        write(out/(phase+"_summary.json"),output)
        digest=hashlib.sha256(encode(output)).hexdigest()
        if audit:
            assert parent["sha256"]==digest
        write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=digest,seconds=time.monotonic()-start))
        print(summary)
    except BaseException as exc:
        write(out/(phase+"_failure.json"),dict(kind=type(exc).__name__,source=SOURCE))
        raise


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("--freeze",required=True)
    opts=parser.parse_args()
    run(opts.phase,opts.freeze)
