"""One bundled correction. Historical results and original report/output versions stay sealed."""
from collections import Counter,defaultdict
from pathlib import Path
import gzip
import hashlib
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import page_turn_repetition as turns,line_fragment_words as eva,fsg_line_fragments as fg
from src.statistics import line_junction_roles as roles,hidden_line_breaks as hidden
from tools.run_fsg_line_fragments import FILES,FSG,encode,write,install_guard

SPEC="experiments/PROPOSED_INHERITED_LINKED_CORRECTION.md"


def run(phase,freeze):
    assert phase in ("producer","auditor")
    audit=phase=="auditor"
    for f in (SPEC,"tools/run_inherited_linked_correction.py","src/statistics/page_turn_repetition.py",
              "src/statistics/line_fragment_words.py","src/statistics/fsg_line_fragments.py","src/statistics/fsg_dictionary.py",
              "src/statistics/line_junction_roles.py","src/statistics/hidden_line_breaks.py","src/corpus/ivtff.py",
              "src/corpus/train_label_prose.py","tools/run_fsg_line_fragments.py","tools/run_positional_captions.py",
              "tools/profile_cell_runner.py"):
        assert (ROOT/f).read_bytes()==subprocess.check_output(["git","show",freeze+":"+f])
    out=ROOT/"results/EVA_LINKED_CORRECTION_20261123"
    out.mkdir(parents=True,exist_ok=True)
    allow=set()
    install_guard(SPEC,out,allow,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    start=time.monotonic()
    seal=hashlib.sha256()
    def save(label,obj,exact=True):
        content=encode(obj)
        write(out/(phase+"_"+label+".json"),obj)
        if audit and exact:
            assert (out/("producer_"+label+".json")).read_bytes()==content
        seal.update(content)
        if time.monotonic()-start>600:
            raise TimeoutError("phase cap")
    with (out/(phase+"_passes.jsonl")).open("xb") as log:
        def admit(pair,decoded=False):
            f,h=pair
            log.write(encode([f,h,decoded])+b"\n")
            log.flush()
            p=ROOT/f
            allow.add(p)
            try:
                content=p.read_bytes()
            finally:
                allow.remove(p)
            if decoded:
                content=gzip.decompress(content)
            assert hashlib.sha256(content).hexdigest()==h
            return content
        split=json.loads(admit(FILES[1]))
        rows=[json.loads(l) for l in gzip.decompress(admit(FILES[0])).splitlines()]
        ledger=json.loads(admit(FSG,True))
        assert len(rows)==5464 and len(ledger)==1862
    inherited=defaultdict(set)
    for r in rows:
        if r["locator"] in "=~&/":
            inherited[r["source_id"],r["page"]].update((r["locus_number"],r["locus_number"]-1))
    flagged=Counter()
    old_admissible=[]
    for r in rows:
        assert r["split"]==split[r["folio_group"]]["split"]=="train"
        linked="linked_fragment" in r["line_analysis_exclusions"]
        assert linked==(r["locus_number"] in inherited[r["source_id"],r["page"]])
        if not linked or r["folio_group"] in ("f1","f116") or r["locus_id"]=="f111r.14":
            continue
        flagged[r["source_id"]]+=1
        prior=turns.native_edge(dict(r,line_analysis_exclusions=[e for e in r["line_analysis_exclusions"] if e!="linked_fragment"]))
        if prior["first"] or prior["last"]:
            old_admissible.append([r["source_id"],r["locus_id"],r["locus_type"],bool(prior["words"])])
    save("eligibility",dict(flagged=flagged,formerly_readable=old_admissible))
    pairs=turns.page_pairs(split)
    edges=turns.native_edges(rows,split,pairs)
    page_runs={v:turns.measure(es,pairs,audit) for v,es in edges.items()}
    save("E2340",dict(individual=page_runs,combined=turns.envelope(page_runs["ZL"],page_runs["IT"])))
    views=eva.collect(rows,split)
    views["FSG"]=fg.collect(ledger,split,audit)
    measures={}
    for v,view in views.items():
        measures[v]=eva.analyze(view,audit)
        save("E2343_44_"+v,measures[v])
    save("E2344_shared",fg.matched(measures))
    eligible={v:roles.pools(frame)[2] for v,frame in views.items()}
    shared=set.intersection(*eligible.values())
    for v,view in views.items():
        for tag,roster in (("common",shared),("all",eligible[v])):
            save("E2345_"+v+"_"+tag,roles.measures(view,roster,audit))
    full=hidden.inputs(ledger,rows,split,audit)
    shared=set.intersection(*(set(d) for d in full.values()))
    for v,data in full.items():
        pred=hidden.predict(data,audit)
        margins=[[list(k),p] for k,p in sorted(pred.items())]
        save("E2346_"+v+"_margins",margins,False)
        if audit:
            old=json.loads((out/("producer_E2346_"+v+"_margins.json")).read_bytes())
            assert len(old)==len(margins)
            for (k,a),(l,b) in zip(old,margins):
                assert k==l and all(abs(x-y)<=1e-6 and (x<0)==(y<0) and (x>0)==(y>0)
                                     for x,y in zip(sum(a,[]),sum(b,[])))
        save("E2346_"+v,dict(common=hidden.performance(pred,shared),
                              all=hidden.performance(pred,set(data))),False)
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=seal.hexdigest(),seconds=round(time.monotonic()-start,2)))


if __name__=="__main__":
    run(*sys.argv[1:])
