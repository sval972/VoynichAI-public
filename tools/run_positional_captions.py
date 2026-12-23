"""Run the frozen TRAIN caption list comparison without opening manuscript images or raw sources."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import calendar_caption_inventory as captions, positional_caption_cycles as study
from tools.run_leaf_return_process import install_guard, write, encode

SPEC = "experiments/E2316_POSITIONAL_CAPTION_CYCLES.md"
FILES = [("results/E719/v1/TRAIN_source_rows.jsonl.gz","2e80d5f8a2e3cd58b8905b12b94862f2dae89b086c7aae8e3d95910931cd7cdc"),
         ("data/metadata/folio_split.json","8bbc9d6aa1cb718e4f18b1af2ad3a07368d9aa0542d95e99d318ace087c5006e")]


def run(phase, freeze, owned=False):
    assert phase in ("producer","auditor")
    if owned:
        base = ROOT/"results/preparation/20261123_positional_captions"
        files = json.loads((base/"files.json").read_bytes())
        out = base/"out"
    else:
        files = FILES
        assert freeze==subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
        for name in [SPEC,"src/statistics/positional_caption_cycles.py","tools/run_positional_captions.py","tools/run_calendar_caption_inventory.py","src/statistics/calendar_caption_inventory.py",
                     "src/corpus/train_label_prose.py","src/corpus/ivtff.py","tools/run_leaf_return_process.py",
                     "tools/profile_cell_runner.py"]:
            assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
        out = ROOT/"results/E2316"
    out.mkdir(parents=True,exist_ok=True)
    allowed = set()
    install_guard(SPEC,out,allowed,set())
    write(out/(phase+"_start.json"),dict(files=files,freeze=freeze))
    data = []
    with (out/(phase+"_journal.jsonl")).open("xb") as log:
        for filename,digest in files:
            path = ROOT/filename
            log.write(encode([filename,digest])+b"\n")
            log.flush()
            allowed.add(path)
            try:
                raw = path.read_bytes()
            finally:
                allowed.remove(path)
            assert hashlib.sha256(raw).hexdigest()==digest
            data.append(raw)
    rows = [json.loads(line) for line in gzip.decompress(data[0]).splitlines()]
    if not owned:
        assert len(rows)==5464
    views = captions.captions(rows,json.loads(data[1]))
    result = {}
    for v,pages in views.items():
        result[v] = study.assess(pages,captions.PAGES,phase=="auditor")
        write(out/(phase+"_"+v+".json"),result[v])
        if phase=="auditor":
            assert (out/("producer_"+v+".json")).read_bytes()==encode(result[v])
    write(out/(phase+"_receipt.json"),dict(sha256=hashlib.sha256(encode(result)).hexdigest(),freeze=freeze))
    print({v:r["up_to_30_single"]["floor"]["joint"] for v,r in result.items()})


if __name__=="__main__":
    phase,freeze = sys.argv[1:3]
    run(phase,freeze,freeze=="owned")
