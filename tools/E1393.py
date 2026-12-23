"""Score the fixed Currier distinct-count cue on off-fold novel spellings."""
from collections import defaultdict
from hashlib import sha256
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1392 as previous

base, archive = previous.base, previous.archive
META, LABELS = previous.META, previous.LABELS
OUT = "results/E1393"
REG = "data/metadata/E1393_registration.json"
CLOSURE = "data/metadata/E1392_exposure_and_closure.json"
CLASSES = ("novel", "seen")


def vocabularies(lines,audit):
    if audit:
        mask = defaultdict(int)
        for fold,words in lines:
            for word in words:
                mask[word] |= 1 << fold
        return {f:{w for w,m in mask.items() if m & ~(1 << f)} for f in range(5)}
    return {f:{w for fold,words in lines if fold!=f for w in words} for f in range(5)}


def prepare(frame,labels,old,audit):
    by_index = {r["source_index"]:r["line"].split(" ") for r in frame}
    fit_vocab = vocabularies([(r["fold"],by_index[r["source_index"]]) for r in frame],audit)
    by_rep,lines = previous.prepare(frame,labels,audit)
    support,rows,_,coarse,totals = previous.fitting(by_rep["grouped"],lines,"grouped",audit)
    assert support == old["support"] and support["passes"]
    annotated = {kind:[] for kind in CLASSES}
    for row in rows:
        sid,i,_,fold,_,_,_ = row
        kind = "seen" if by_index[sid][i] in fit_vocab[fold] else "novel"
        annotated[kind].append(row)
        if kind == "novel":
            lines[sid].setdefault("novel_scored_indices",[]).append(i)
    assert sum(map(len,annotated.values())) == support["scored_words"]
    assert sum(len(r.get("novel_scored_indices",[])) for r in lines.values()) == len(annotated["novel"])

    def counts(rs):
        return dict(words=len(rs),groups=len({r[2] for r in rs}),folds=len({r[3] for r in rs}))

    metrics = {kind:counts(rs) | {"cohorts":{l:counts([r for r in rs if r[4]==l]) for l in LABELS}}
               for kind,rs in annotated.items()}
    novel = metrics["novel"]
    passes = (novel["words"]>=300 and novel["groups"]>=10 and novel["folds"]>=4 and
              all(x["words"]>=50 and x["groups"]>=4 for x in novel["cohorts"].values()))
    record = dict(support=dict(passes=passes,original=support,by_novelty=metrics),identities=list(lines.values()),
                  fitting_vocabulary={str(f):len(words) for f,words in fit_vocab.items()})
    return record,annotated,coarse,totals


def score(prepared,original,audit,seed):
    record,annotated,coarse,totals = prepared
    groups = {kind:defaultdict(list) for kind in CLASSES}
    labels = {}
    for kind,rows in annotated.items():
        for _,_,g,f,label,cell,p in rows:
            n,k = cell[1],1+max(p)
            prior = previous.mass(previous.VOCAB["grouped"],n,k)*previous.stirling(n,k)
            r = previous.ratio(coarse[f][label,cell,k],sum(coarse[f][l,cell,k] for l in LABELS),
                               totals[f][label,cell],sum(totals[f][l,cell] for l in LABELS),prior,audit)
            groups[kind][g].append(log2(float(r)))
            labels[g] = label
    groups["all"] = {g:groups["novel"].get(g,[])+groups["seen"].get(g,[]) for g in labels}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    ledgers,summaries,cohort_means = {},{},{}
    for kind,rs in groups.items():
        ledgers[kind] = {g:dict(group=g,glyphs=len(xs),gain_bits=fsum(xs)) for g,xs in sorted(rs.items())}
        summaries[kind] = sampler(list(ledgers[kind].values()),seed)["summary"]
        cohort_means[kind] = {}
        for l in LABELS:
            selected = [r for g,r in ledgers[kind].items() if labels[g]==l]
            cohort_means[kind][l] = fsum(r["gain_bits"]/r["glyphs"] for r in selected)/len(selected) if selected else None
    for g,row in ledgers["all"].items():
        components = [ledgers[k][g] for k in CLASSES if g in ledgers[k]]
        assert row["glyphs"] == sum(r["glyphs"] for r in components)
        assert abs(row["gain_bits"]-fsum(r["gain_bits"] for r in components)) < 1e-10
    for k in ("mean","pooled"):
        assert abs(summaries["all"][k]-original["summaries"]["distinct"][k]) < 1e-10
    return record | dict(summaries=summaries,group_scores=ledgers,cohort_means=cohort_means)


def evaluate(read,old,audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    meta = read(META)
    prepared = {}
    for v in base.VIEWS:
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        base.validate_frame(frame,split,folds,base.ALPHABET)
        labels = previous.previous.annotation.labels(meta,v,split,folds)
        prepared[v] = prepare(frame,labels,old[v]["grouped"],audit)
    if not all(p[0]["support"]["passes"] for p in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:p[0] for v,p in prepared.items()})
    views = {v:score(p,old[v]["grouped"],audit,1393000+i) for i,(v,p) in enumerate(prepared.items())}
    values = [d["summaries"]["novel"] for d in views.values()]
    outcome = "UNRESOLVED"
    if all(s["mean"]>.015 and s["low"]>0 for s in values):
        outcome = "NOVEL_GAIN"
    elif all(s["mean"]<-.015 and s["high"]<0 for s in values):
        outcome = "NOVEL_LOSS"
    elif all(s["low"]>=-.015 and s["high"]<=.015 for s in values):
        outcome = "SMALL_NOVEL_GAIN"
    return dict(outcome=outcome,views=views)


def selfcheck(audit):
    previous.selfcheck(audit)
    vocab = vocabularies([(0,["aa","ee"]),(1,["ee","qq"]),(1,["ii"])],audit)
    assert vocab[0] == {"ee","qq","ii"} and vocab[1] == {"aa","ee"}
    assert vocab[2] == {"aa","ee","ii","qq"}
    assert vocab == vocabularies([(1,["qq","ee","ii"]),(0,["aa","ee"])],not audit)


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed == previous.previous.sources() and all(base.sha(p)==h for p,h in reg["bindings"].items())
    old = base.load(CLOSURE)
    assert old["closed"] and old["auditor"]["status"] == "AUDIT_PASS"
    if preflight:
        print(f"{phase}: exact novelty, excluded folds and frozen count probability fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start, consumed = time.monotonic(), []
    cap = 4*1024**2
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                if path == META:
                    with (ROOT/path).open("rb") as source:
                        blob = source.read(cap+1)
                    assert len(blob)<=cap and sha256(blob).hexdigest()==allowed[path]
                else:
                    blob = archive.read_once(path,allowed[path],cap=cap)
                return json.loads(blob)

            result = evaluate(read,old["auditor"]["views"],audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p:base.sha(p)}
            base.near(result,base.readgz(p),"novel distinct counts")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < cap
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       views={v:{k:d[k] for k in ("support","summaries","cohort_means") if k in d}
                              for v,d in result["views"].items()},outputs={output:base.sha(output)},
                       sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
