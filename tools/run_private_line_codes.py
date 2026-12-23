"""Bound the coverage of completely private line dictionaries."""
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
from src.statistics import unanchored_reading_code as reading, private_line_codes as study
from tools.run_leaf_return_process import SOURCES,HASHES,write,encode,install_guard

from tools.run_annotated_substitution_surplus import SOURCES as HISTORICAL

SPEC = "experiments/E2303_PRIVATE_LINE_CODES.md"


def run(phase,freeze,owned):
    start_time = time.monotonic()
    if owned:
        base = ROOT/"results/preparation/20261123_private_lines"/owned
        paths = [base/n for n in ("ledger.gz","profile.gz","split.json","folds.json","Latin.conllu","Gothic.conllu")]
        hashes = json.loads((base/"hashes.json").read_bytes())
        assert not set(hashes) & set(HASHES)
        out = base/"out"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        modules = [SPEC,"src/statistics/private_line_codes.py","tools/run_private_line_codes.py", "tools/run_phrase_code_exceptions.py","src/statistics/phrase_code_exceptions.py","src/statistics/phrase_edge_rewiring.py","src/statistics/position_key_power.py","src/statistics/ending_agreement.py","src/statistics/lemma_control.py","tools/run_annotated_substitution_surplus.py", "src/statistics/whole_line_recurrence.py","tools/run_whole_line_recurrence.py", "tools/run_unanchored_reading_code.py", "tools/run_leaf_return_process.py",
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
        out = ROOT/"results/E2303"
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
            args.append(json.loads(raw) if i<4 else study.historical(raw,("Latin","Gothic")[i-4],bool(owned)))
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
    layouts=study.roster(books)
    save("geometry",layouts)
    for view,layout in layouts.items():
        manuscript = study.native(books[view],layout)
        save(view+"_native_shapes",manuscript)
        needed = sum(n+1 for _,n in layout)
        summaries[view]={}
        for name,(stream,source_record) in zip(("Latin","Gothic"),args[4:],strict=True):
            starts = study.locations(len(stream),needed)
            samples = [study.sample(stream,i,layout) for i in starts]
            targets,controls=[],[]
            for i,sample in enumerate(samples):
                losses,proof = study.compare(sample,manuscript,audit,True)
                targets.append(losses)
                save(view+"_"+name+"_"+str(i),dict(start=starts[i],sample=sample,losses=losses,assignments=proof))
                for j,other in enumerate(samples):
                    if i!=j:
                        losses,_ = study.compare(sample,other,audit,False)
                        controls.append(losses)
                if time.monotonic()-start_time>1200:
                    raise TimeoutError("twenty minute phase cap at historical sample")
            save(view+"_"+name+"_controls",controls)
            summaries[view][name]=dict(provenance=source_record,lines=len(layout),samples=len(samples),
                           controls=len(controls),result=study.decisions(targets,controls,len(layout)))
    write(out/(phase+"_summary.json"),summaries)
    digest = hashlib.sha256(encode(summaries)).hexdigest()
    if audit:
        assert (out/"producer_summary.json").read_bytes()==encode(summaries)
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=digest,seconds=round(time.monotonic()-start_time,2)))
    print({v:{n:r["samples"] for n,r in ds.items()} for v,ds in summaries.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("--owned",choices=("formula","distinct"))
    parser.add_argument("--freeze",default="invented")
    a=parser.parse_args()
    run(a.phase,a.freeze,a.owned)
