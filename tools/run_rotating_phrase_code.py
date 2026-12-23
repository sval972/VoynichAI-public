"""Guarded line-parity certificate with independent column-rank audit."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import unanchored_reading_code as reading, rotating_phrase_code as study
from tools.run_leaf_return_process import SOURCES,HASHES,write,encode,install_guard

from tools.run_annotated_substitution_surplus import SOURCES as HISTORICAL

SPEC = "experiments/E2297_ROTATING_PHRASE_CODE.md"


def run(phase,freeze,owned):
    start_time = time.monotonic()
    if owned:
        base = ROOT/"results/preparation/20261123_phrase_codes"/owned
        paths = [base/n for n in ("ledger.gz","profile.gz","split.json","folds.json","Latin.conllu","Gothic.conllu")]
        hashes = json.loads((base/"hashes.json").read_bytes())
        assert not set(hashes) & set(HASHES)
        out = ROOT/"results/preparation/20261123_rotation"/owned
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        modules = [SPEC, "tools/run_rotating_phrase_code.py","src/statistics/rotating_phrase_code.py", "tools/run_phrase_code_exceptions.py","src/statistics/phrase_code_exceptions.py","src/statistics/phrase_edge_rewiring.py","src/statistics/position_key_power.py","src/statistics/ending_agreement.py","src/statistics/lemma_control.py","tools/run_annotated_substitution_surplus.py", "src/statistics/whole_line_recurrence.py","tools/run_whole_line_recurrence.py", "tools/run_unanchored_reading_code.py", "tools/run_leaf_return_process.py",
                   "src/statistics/unanchored_reading_code.py","src/statistics/native_rewrite_transfer.py","src/statistics/page_edit_support.py","src/statistics/leaf_pairing.py",
                   "src/statistics/leaf_return_process.py","src/statistics/leaf_word_evaluation.py",
                   "src/statistics/leaf_word_generation.py","src/statistics/triple_rank_substitutions.py",
                   "tools/run_triple_rank_substitutions.py","tools/profile_cell_runner.py"]
        for name in modules:
            assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
        paths = [ROOT/p for p in (*SOURCES[:3],"data/metadata/E005_development_folds.json")]
        hashes = (*HASHES[:3],"a1dae35e7c85820d7b964ff8f682e4a269fcb52dc2ab833b34061bcfbb6ecf56")
        paths.extend(ROOT/HISTORICAL[name][0] for name in ("Latin","Gothic"))
        hashes=(*hashes,*(HISTORICAL[name][1] for name in ("Latin","Gothic")))
        out = ROOT/"results/E2297"
    out.mkdir(parents=True,exist_ok=True)
    allowed = set()
    install_guard(SPEC,out,allowed,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    args = []
    with (out/(phase+"_admissions.jsonl")).open("xb") as journal:
        for i,(p,h) in enumerate(zip(paths,hashes,strict=True)):
            journal.write(encode([p.relative_to(ROOT).as_posix(),h])+b"\n")
            journal.flush()
            allowed.add(p)
            try:
                raw = p.read_bytes()
            finally:
                allowed.remove(p)
            if i==0:
                raw = gzip.decompress(raw)
            assert hashlib.sha256(raw).hexdigest()==h
            if i==1:
                raw = gzip.decompress(raw)
            args.append(json.loads(raw) if i<4 else study.prior.historical(raw,("Latin","Gothic")[i-4],bool(owned)))
    if not owned:
        assert len(args[0])==1862
    books,folds = reading.projection(*args[:4])
    audit = phase=="auditor"
    def save(key,value):
        data = encode(value)
        name = key+".json.gz"
        with (out/(phase+"_"+name)).open("xb") as f:
            f.write(gzip.compress(data,mtime=0))
        if audit:
            assert data==gzip.decompress((out/("producer_"+name)).read_bytes())
    summaries={}
    layouts=study.prior.roster(books)
    save("geometry",layouts)
    for view,layout in layouts.items():
        native=study.material(layout,rows=books[view])
        tabs,types,_=study.windows(native)
        target=study.measure(tabs,types,[0]*len(native),1)
        assert target==study.direct(native,[0]*len(native),1)
        save(view+"_target",target)
        needed=sum(n+1 for _,n in layout)
        summaries[view]=dict(native=target,sources={})
        for name,(stream,source_record) in zip(("Latin","Gothic"),args[4:],strict=True):
            panels=[]
            for j,offset in enumerate(study.prior.locations(len(stream),needed)):
                lines=study.material(layout,stream=stream,start=offset)
                panel=study.sample(lines,target,audit)
                panel.update(start=offset,end=offset+needed)
                save(view+"_"+name+"_"+str(j),panel)
                panels.append(panel)
                if time.monotonic()-start_time>1200:
                    raise TimeoutError("twenty-minute phase cap")
            summaries[view]["sources"][name]=dict(provenance=source_record,**study.summarize(panels))
    write(out/(phase+"_summary.json"),summaries)
    digest = hashlib.sha256(encode(summaries)).hexdigest()
    if audit:
        assert (out/"producer_summary.json").read_bytes()==encode(summaries)
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=digest,seconds=round(time.monotonic()-start_time,2)))
    print({v:{n:t["status"] for n,t in r["sources"].items()} for v,r in summaries.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("--owned",choices=("formula","distinct"))
    parser.add_argument("--freeze",default="invented")
    a=parser.parse_args()
    run(a.phase,a.freeze,a.owned)
