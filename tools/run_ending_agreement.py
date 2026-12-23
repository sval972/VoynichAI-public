"""One immutable annotated training source per phase."""
from pathlib import Path
import argparse,gzip,hashlib,subprocess,sys,time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.run_annotated_substitution_surplus import SOURCES,save,encode,install_guard
from src.statistics import ending_agreement as study

SPEC="experiments/E2285_READABLE_ENDING_AGREEMENT.md"


def run(phase,name,freeze):
    start=time.monotonic()
    if name in SOURCES:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for f in (SPEC,"tools/run_ending_agreement.py","src/statistics/ending_agreement.py",
                  "src/statistics/hidden_word_context.py","src/statistics/annotated_substitution_surplus.py",
                  "src/statistics/lemma_control.py","tools/run_annotated_substitution_surplus.py","tools/profile_cell_runner.py"):
            assert (ROOT/f).read_bytes()==subprocess.check_output(["git","show",freeze+":"+f])
        path,digest=SOURCES[name]
        source=ROOT/path
        out=ROOT/"results/E2285"/name
    else:
        base=ROOT/"results/preparation/20261123_ending_agreement"/name
        source=base/"fixture.conllu"
        digest=(base/"hash.txt").read_text()
        assert digest not in [h for p,h in SOURCES.values()]
        out=base/"out"
    out.mkdir(parents=True,exist_ok=True)
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    save(out/(phase+"_started.json"),dict(source=source.relative_to(ROOT).as_posix(),sha256=digest,freeze=freeze))
    allowed.add(source)
    try:raw=source.read_bytes()
    finally:allowed.remove(source)
    assert hashlib.sha256(raw).hexdigest()==digest
    books,projection=study.project(raw,name)
    del raw
    save(out/(phase+"_projection.json"),projection)
    audit=phase=="auditor"
    groups={}
    for fold in range(5):
        reader=study.model(study.fitting(books,fold),audit)
        for g,edges in books.items():
            if g%5!=fold:continue
            groups[g]=study.block_result(edges,reader)
            value=encode(groups[g])
            with (out/(phase+"_"+str(g)+".json.gz")).open("xb") as f:
                f.write(gzip.compress(value,mtime=0))
            if audit:assert value==gzip.decompress((out/("producer_"+str(g)+".json.gz")).read_bytes())
            if time.monotonic()-start>900:raise TimeoutError("15 minute source-phase cap")
    res=study.summary(dict(sorted(groups.items())),study.PANELS,2285000+100*int(name=="Gothic"))
    save(out/(phase+"_summary.json"),res)
    if audit:
        for item in ("projection","summary"):
            assert (out/("producer_"+item+".json")).read_bytes()==(out/("auditor_"+item+".json")).read_bytes()
    save(out/(phase+"_receipt.json"),dict(freeze=freeze,summary_sha256=hashlib.sha256(encode(res)).hexdigest(),seconds=round(time.monotonic()-start,2)))
    print(name,phase,{k:v["status"] for k,v in res.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("producer","auditor"))
    p.add_argument("name",choices=("Latin","Gothic","agreement","flat","echo"))
    p.add_argument("--freeze",default="invented")
    args=p.parse_args()
    run(args.phase,args.name,args.freeze)
