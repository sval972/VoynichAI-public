"""Compare causal continuous and word-bounded sign reuse on complete lines."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2191 as previous
from tools import E2194_span as span

base, page, encode, markers = previous.base, previous.page, previous.encode, previous.markers
joint = previous.joint
SOURCE, VIEWS = previous.SOURCE, previous.VIEWS
HARD_SECONDS = 750
OUT = "results/E2194"
REG = "data/metadata/E2194_registration.json"
PROTOCOL = "experiments/E2194_CONTINUOUS_SPAN_REUSE_PROTOCOL.md"
CODE = "tools/E2194.py"
ALPHABET = tuple(sorted(set(joint.grouped.ALPHABET) | {" "}))
MODELS = ("FRESH","SPAN","BOUNDED")
PANELS = ("FULL","UNFAMILIAR","FAMILIAR")
CONTRASTS = (("SPAN_BOUNDED",1,2),("SPAN_FRESH",1,0),("BOUNDED_FRESH",2,0))
METRICS = ("WORDS_PER_LINE","UNFAMILIAR","EXACT_PAIR","DISTINCT_PAIR","INVALID_SPACE")
TOLERANCES = (.2,.02,.002,.005,.01)
DRAWS = 19


def line_records(rows):
    by_line = defaultdict(list)
    for row in rows:
        by_line[row["page"],row["locus"]].append(row)
    result = []
    for (p,locus), words in by_line.items():
        words.sort(key=lambda row:row["i"])
        assert len({w["i"] for w in words}) == len(words)
        assert len({(w["source_line_start"],w["group"],w["fold"]) for w in words}) == 1
        first = words[0]
        text = " ".join(w["word"] for w in words)
        assert text and not text.startswith(" ") and not text.endswith(" ") and "  " not in text
        result.append(dict(page=p,locus=locus,group=first["group"],fold=first["fold"],
            start=first["source_line_start"],text=text,
            source_word_indices=[w["i"] for w in words]))
    return sorted(result,key=lambda row:(row["page"],row["start"],row["locus"]))


def causal_cases(lines):
    past = defaultdict(list)
    result = []
    for row in lines:
        pool = span.make_pool(past[row["page"]])
        result.append(row | dict(pool=pool,available_addresses=sum(map(len,past[row["page"]]))))
        past[row["page"]].append(row["text"])
    return result


def moments(lines, stock):
    totals = [0]*7
    for text in lines:
        words = [w for w in text.split(" ") if w]
        pairs = exact = distinct = 0
        for j,w in enumerate(words):
            for u in words[:j]:
                pairs += 1
                exact += w == u
                distinct += len(w)==len(u) and sum(a!=b for a,b in zip(w,u))==1
        totals = [a+b for a,b in zip(totals,(1,len(words),sum(w not in stock for w in words),pairs,
                    exact,distinct,int(text.startswith(" ") or text.endswith(" ") or "  " in text)),strict=True)]
    return totals


def moment_rates(counts):
    lines,words,novel,pairs,exact,distinct,invalid = counts
    assert lines and min(counts)>=0 and novel<=words and exact+distinct<=pairs and invalid<=lines
    return (words/lines,novel/words if words else 0.,exact/pairs if pairs else 0.,
            distinct/pairs if pairs else 0.,invalid/lines)


def word_blocks(text, increments, stock):
    counts = Counter()
    sums = {p:np.zeros(3) for p in PANELS[1:]}
    cursor = 0
    for j,word in enumerate(text.split(" ")):
        stop = cursor+len(word)+(cursor+len(word)<len(text))
        name = "FAMILIAR" if word in stock else "UNFAMILIAR"
        sums[name] += increments[:,cursor:stop].sum(axis=1)
        counts[name] += 1
        cursor = stop
    assert cursor == len(text)
    return dict(counts),{p:list(x) for p,x in sums.items()}


def group_record(cases, law, stock, parameters, seed, audit, budget):
    counts = Counter(lines=len(cases),symbols=0,words=0,no_pool=0,truncated=0,available_addresses=0,kept_addresses=0)
    totals = {p:np.zeros(3) for p in PANELS}
    word_counts = Counter()
    proof = []
    line_scores = []
    for j,case in enumerate(cases):
        text = case["text"]
        q = law.path(text)
        increments = [np.log2(q)]
        for model in MODELS[1:]:
            fit = parameters[model]
            bits,_ = span.filter_line(text,q,case["pool"],law.alphabet,fit["onset"],fit["persistence"],
                                      model=="BOUNDED",audit)
            increments.append(bits)
        increments = np.array(increments)
        complete = increments.sum(axis=1)
        parts,sums = word_blocks(text,increments,stock)
        assert np.max(np.abs(complete-np.array(sums["FAMILIAR"])-np.array(sums["UNFAMILIAR"])))<1e-9
        totals["FULL"] += complete
        for panel in PANELS[1:]:
            totals[panel] += sums[panel]
            word_counts[panel] += parts.get(panel,0)
        counts["symbols"] += len(text)
        counts["words"] += sum(parts.values())
        counts["no_pool"] += not case["pool"]
        counts["truncated"] += case["available_addresses"]>span.ADDRESS_CAP
        counts["available_addresses"] += case["available_addresses"]
        counts["kept_addresses"] += len(case["pool"])
        proof.append([case["locus"],sha256(encode(case["pool"])).hexdigest(),case["available_addresses"]])
        line_scores.append(dict(locus=case["locus"],symbols=len(text),scores=list(complete),
                                blocks=dict(counts=parts,sums=sums)))
        budget()
    generated = {model:[] for model in MODELS}
    generated_moments = {model:[] for model in MODELS}
    for mi,model in enumerate(MODELS):
        for draw in range(DRAWS):
            rng = Random(seed+100000*mi+draw)
            past = defaultdict(list)
            output = []
            for case in cases:
                pool = span.make_pool(past[case["page"]])
                fit = parameters.get(model,dict(onset=.125,persistence=.5))
                text = span.draw_line(len(case["text"]),pool if model!="FRESH" else [],law,
                    fit["onset"],fit["persistence"],model=="BOUNDED",rng)
                assert len(text)==len(case["text"])
                output.append(text)
                past[case["page"]].append(text)
                budget()
            generated[model].append(output)
            generated_moments[model].append(moments(output,stock))
    return dict(counts=dict(counts),panels={p:dict(n=counts["symbols"] if p=="FULL" else word_counts[p],
        sums=list(totals[p])) for p in PANELS},lines=[{k:r[k] for k in r if k not in ("pool","available_addresses")} for r in cases],
        line_scores=line_scores,causal_source_sha256=sha256(encode(proof)).hexdigest(),
        observed=moments([r["text"] for r in cases],stock),
        generated=generated,generation=dict(seed=seed,draws=DRAWS,moments=generated_moments,
          sha256={model:[sha256(encode(x)).hexdigest() for x in xs] for model,xs in generated.items()}))


def assess(book,panel,seed,audit):
    cells = {g:r for g,r in book.items() if r["panels"][panel]["n"]}
    lines = sum(r["counts"]["lines"] for r in cells.values())
    n = sum(r["panels"][panel]["n"] for r in cells.values())
    ok = lines>=200 and len(cells)>=20 if panel=="FULL" else n>=150 and len(cells)>=15
    tests = {}
    for k,(name,plus,minus) in enumerate(CONTRASTS):
        values = {g:(r["panels"][panel]["sums"][plus]-r["panels"][panel]["sums"][minus])/r["panels"][panel]["n"]
                  for g,r in cells.items()}
        tests[name] = joint.memory.infer(values,seed+k,audit,.005 if panel=="FULL" else .02) if ok else dict(status="UNASSESSABLE")
    return dict(support=dict(n=n,lines=lines,groups=len(cells),passes=ok),tests=tests)


def generation_summary(book):
    actual = np.mean([moment_rates(r["observed"]) for _,r in sorted(book.items())],axis=0)
    summary = {}
    for model in MODELS:
        rates = np.array([np.mean([moment_rates(r["generation"]["moments"][model][draw]) for _,r in sorted(book.items())],axis=0)
                          for draw in range(DRAWS)])
        tests = {}
        for j,name in enumerate(METRICS):
            lo,hi,mean = float(rates[:,j].min()),float(rates[:,j].max()),float(rates[:,j].mean())
            tests[name] = dict(actual=float(actual[j]),mean=mean,range=[lo,hi],margin=TOLERANCES[j],
                              passes=bool(lo<=actual[j]<=hi and abs(actual[j]-mean)<=TOLERANCES[j]))
        summary[model] = dict(tests=tests,joint=all(v["passes"] for v in tests.values()),
           zero_word_groups=[sum(r["generation"]["moments"][model][draw][1]==0 for r in book.values()) for draw in range(DRAWS)],
           zero_pair_groups=[sum(r["generation"]["moments"][model][draw][3]==0 for r in book.values()) for draw in range(DRAWS)])
    return summary


def verdict(views):
    tests=[v["panels"]["FULL"]["tests"] for v in views.values()]
    if any(t["SPAN_BOUNDED"]["status"]=="UNASSESSABLE" for t in tests):
        return "UNASSESSABLE"
    winner = None
    if all(t["SPAN_BOUNDED"]["status"]=="POSITIVE" and t["SPAN_FRESH"]["status"]=="POSITIVE" for t in tests):
        winner = "SPAN"
    if all(t["SPAN_BOUNDED"]["status"]=="NEGATIVE" and t["BOUNDED_FRESH"]["status"]=="POSITIVE" for t in tests):
        winner = "BOUNDED"
    if winner:
        guard = True
        for v in views.values():
            for name in ("SPAN_BOUNDED",winner+"_FRESH"):
                result = v["panels"]["UNFAMILIAR"]["tests"][name]
                if result["status"]=="UNASSESSABLE":
                    guard = False
                    continue
                interval = result["effect"]["range"]
                deletion = result["effect"]["deletion"]
                lower = -max(interval[1],deletion[1]) if name=="SPAN_BOUNDED" and winner=="BOUNDED" else min(interval[0],deletion[0])
                guard &= lower > -.02
        if not guard:
            return winner+"_SCORE_WIN_UNFAMILIAR_GUARD_FAILS"
        return winner+("_JOINT_ADEQUATE" if all(v["generation"][winner]["joint"] for v in views.values()) else "_PREDICTIVE_ONLY")
    if all(t["SPAN_BOUNDED"]["status"]=="EQUIVALENT" for t in tests):
        return "SPAN_BOUNDED_EQUIVALENT"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material = joint.grouped.input_rows(raw,entries,audit,budget)
    views = {}
    for vi,view in enumerate(VIEWS):
        assert len(material[view])==(5000,12676)[vi]
        lines = line_records(material[view])
        groups = defaultdict(list)
        for row in lines:
            groups[row["group"]].append(row)
        fits,book = {},{}
        for fold in range(5):
            reserve = (fold+1)%5
            train = {g for g in groups if folds[g] not in (fold,reserve)}
            cal = {g for g in groups if folds[g]==reserve}
            held = {g for g in groups if folds[g]==fold}
            assert train and cal and held and not (train&cal or train&held or cal&held)
            build = [r["text"] for r in lines if r["group"] in train]
            stock = {w for text in build for w in text.split(" ")}
            law = span.SignLaw(build,ALPHABET,audit)
            calibration = causal_cases([r for r in lines if r["group"] in cal])
            parameters = {}
            for model in MODELS[1:]:
                checkpoint(dict(stage="BEFORE_EPISODE_FIT",view=view,fold=fold,model=model))
                parameters[model] = span.fit_episodes(calibration,law,model=="BOUNDED",audit,budget)
            fits[str(fold)] = dict(train=sorted(train),cal=sorted(cal),held=sorted(held),fit_symbols=law.count,
                stock_sha256=sha256(encode(sorted(stock))).hexdigest(),parameters=parameters)
            checkpoint(dict(stage="FIT_SEALED",view=view,fold=fold))
            for g in sorted(held):
                book[g] = group_record(causal_cases(groups[g]),law,stock,parameters,
                    219400000+1000000*vi+10000*fold+sorted(groups).index(g),audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=view,fold=fold,group=g))
        assert set(book)==set(groups)
        panels = {p:assess(book,p,2194000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)}
        views[view] = dict(words=len(material[view]),lines=len(lines),fits=fits,ledger=book,panels=panels,
                           generation=generation_summary(book))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        if peak >= 768*1024**2 or time.monotonic()-start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(encode(row))
                stream.flush()
                assert stream.tell()<8*1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json",dict(
                path=path,sha256=digest,role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path,digest,True)
            result = evaluate(raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise

def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        check=base.load(OUT+"/preparation/span_qualification.json")
        assert check["status"]=="PASS" and check["hidden_path_checks"]==13104
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row,split,folds in joint.grouped.owned_records():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        joint.verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["panels"]["FULL"]["support"]["passes"] for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,finite_checks=13104,
        checks=["exact full-size source schema, causal prior retained line pools and predicted spaces",
                "dual twelve-step independently calibrated hidden span filters",
                "nineteen complete causal held-page generations and explicit invalid spaces",
                "common fits and normalized prefix scores with unfamiliar word-block partitions"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    split,folds=markers.aligned.edit.coverage.setup.layout_metadata()
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    path,digest=next(iter(SOURCE.items()))
    if audit:
        joint.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
