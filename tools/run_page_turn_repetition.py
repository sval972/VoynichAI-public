"""Test recorded page-edge repetition on the historical positive control and separate TRAIN views."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import page_turn_repetition as study
from tools.run_positional_captions import FILES as NATIVE
from tools.run_leaf_return_process import install_guard, encode, write

SPEC = "experiments/E2340_PAGE_TURN_REPETITION.md"
HIST = ("data/raw/authentic_ciphers/LR082_manifests/train/hop_1.body",
        "2cab4da990e093283beea5624ce4231df782769505aa615927ab5c52e5b0c3d2")


def run(phase, freeze):
    assert phase in ("producer","auditor")
    audit = phase=="auditor"
    assert freeze==subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    for name in (SPEC,"src/statistics/page_turn_repetition.py","tools/run_page_turn_repetition.py",
                 "src/corpus/author_line_manifest.py","src/corpus/ivtff.py","src/corpus/train_label_prose.py",
                 "tools/run_positional_captions.py","tools/profile_cell_runner.py"):
        assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
    out = ROOT/"results/E2340"
    out.mkdir(parents=True,exist_ok=True)
    permitted = set()
    install_guard(SPEC,out,permitted,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    start = time.monotonic()
    digest = hashlib.sha256()
    def save(label,obj):
        content = encode(obj)
        write(out/(phase+"_"+label+".json"),obj)
        if audit:
            assert (out/("producer_"+label+".json")).read_bytes()==content
        digest.update(content)
    with (out/(phase+"_admissions.jsonl")).open("xb") as log:
        def admit(record):
            name, sha = record
            path = ROOT/name
            log.write(encode(record)+b"\n")
            log.flush()
            permitted.add(path)
            try:
                raw = path.read_bytes()
            finally:
                permitted.remove(path)
            assert hashlib.sha256(raw).hexdigest()==sha
            return raw
        control, sequence = study.control(admit(HIST))
        historic = study.measure(control,sequence,audit)
        save("control",historic)
        calibrated = any(r["competitive"]>=12 and r["counts"]["either"]["yes"]>=8 and
                         r["excess"]>=0.20 for r in historic.values())
        if calibrated:
            split = json.loads(admit(NATIVE[1]))
            pairs = study.page_pairs(split)
            rows = [json.loads(line) for line in gzip.decompress(admit(NATIVE[0])).splitlines()]
            assert len(rows)==5464
            views = study.native_edges(rows,split,pairs)
            fitted = {}
            for v,edges in views.items():
                fitted[v] = study.measure(edges,pairs,audit)
                save(v,fitted[v])
            combined = study.envelope(fitted["ZL"],fitted["IT"])
            save("envelope",combined)
            print({k:[s["n"],s["lower"],s["upper"]] for k,s in combined.items()})
    print({k:[s["counts"]["either"],s["excess"]] for k,s in historic.items()})
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=digest.hexdigest(),
          calibrated=calibrated,seconds=round(time.monotonic()-start,2)))


if __name__=="__main__":
    run(*sys.argv[1:])
