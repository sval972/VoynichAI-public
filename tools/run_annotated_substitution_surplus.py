"""Run one source-bounded phase of the annotated placement calibration."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import annotated_substitution_surplus as study
from tools.profile_cell_runner import install_guard
SPEC="experiments/E2264_ANNOTATED_SUBSTITUTION_SURPLUS.md"
SOURCES={
    "Latin":("results/preparation/20261123_ittb/train2/body.bin","219ab53807a4a02c97bc1851af2fd83ab514ddbfbc1274dfa75e6cc543cd4c7e"),
    "Gothic":("results/preparation/20261123_gothic_dictionary/train2/body.bin","328b605afa4d7f962e5840eb820723ce661b24ded68dfee482d590defe850639"),
}


def encode(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def save(path,obj):
    with path.open("xb") as f:
        f.write(encode(obj))


def run(phase,name,freeze):
    start=time.monotonic()
    owned=name=="invented"
    if owned:
        prefix=ROOT/"results/preparation/20261123_substitution_surplus"
        source=prefix/"fixture.conllu"
        digest=(prefix/"fixture.sha256").read_text().strip()
        assert digest not in [v[1] for v in SOURCES.values()]
        out=prefix/"qualification"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for file in (SPEC,"src/statistics/annotated_substitution_surplus.py","src/statistics/lemma_control.py","tools/run_annotated_substitution_surplus.py","tools/profile_cell_runner.py"):
            assert (ROOT/file).read_bytes()==subprocess.check_output(["git","show",freeze+":"+file])
        path,digest=SOURCES[name]
        source=ROOT/path
        out=ROOT/"results/E2264"/name
    out.mkdir(parents=True,exist_ok=True)
    admitted=set()
    install_guard(SPEC,out,admitted,set())
    audit=phase=="auditor"
    save(out/(phase+"_started.json"),dict(source=source.relative_to(ROOT).as_posix(),role="INVENTED" if owned else "EXTERNAL_DESIGNATED_TRAIN",sha256=digest,freeze=freeze))
    admitted.add(source)
    try:
        raw=source.read_bytes()
    finally:
        admitted.remove(source)
    assert hashlib.sha256(raw).hexdigest()==digest
    seen=set()
    records=[]
    with (out/(phase+"_blocks.jsonl")).open("xb") as stream:
        for block in study.corpus_blocks(raw):
            for sid,*_ in block:
                assert sid not in seen
                seen.add(sid)
            result=study.analyze(block,audit)
            result["block"]=len(records)
            result["sentence_id_sha256"]=hashlib.sha256(encode([r[0] for r in block])).hexdigest()
            records.append(result)
            stream.write(encode(result)+b"\n")
            stream.flush()
            if time.monotonic()-start>480:
                raise TimeoutError("source-phase cap")
    if not owned:
        expected_sentences, expected_words={"Latin":(22775,334407),"Gothic":(3387,34983)}[name]
        assert len(seen)==expected_sentences
        assert sum(r["rows"].get("eligible",0) for r in records)==expected_words
    summaries={level:study.summarize(records,level) for level in study.LEVELS}
    save(out/(phase+"_summary.json"),summaries)
    if audit:
        assert (out/"producer_blocks.jsonl").read_bytes()==(out/"auditor_blocks.jsonl").read_bytes()
        assert (out/"producer_summary.json").read_bytes()==(out/"auditor_summary.json").read_bytes()
    save(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=digest,records=len(records),seconds=round(time.monotonic()-start,2),
        blocks_sha256=hashlib.sha256((out/(phase+"_blocks.jsonl")).read_bytes()).hexdigest(),status="PASS",
        result={k:v["status"] for k,v in summaries.items()}))
    print(name,phase,{k:v["status"] for k,v in summaries.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("producer","auditor"))
    p.add_argument("name",choices=("Latin","Gothic","invented"))
    p.add_argument("--freeze",default="invented")
    a=p.parse_args()
    run(a.phase,a.name,a.freeze)
