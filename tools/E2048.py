"""Test held replacement location with matched blind operation cues."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2037 as previous, E2038 as opportunities, E2041 as location, E2046 as historical

spans,bridge,base,page,encode=previous.spans,previous.bridge,previous.base,previous.page,previous.encode
ref,markers,roles=previous.ref,previous.markers,previous.roles
SOURCE,VIEWS,MAPS=previous.SOURCE,previous.VIEWS,previous.MAPS
Q=opportunities.Q
OUT="results/E2048"
REG="data/metadata/E2048_registration.json"
PROTOCOL="experiments/E2048_BLIND_SITE_TRANSFER_PROTOCOL.md"
CODE="tools/E2048.py"
HARD_SECONDS=540
MARGIN=F(1,100)
MULTI_WORD=((680,1037),(4677,6677))
NAMES=("REPLACE_BASE","INSERT_BASE","REPLACE_INSERT")
CONTRASTS=((1,0),(2,0),(1,2))



def held_graph(graph,units,widths,audit):
    eligible=defaultdict(dict)
    for a,b in graph.edges[-1]:
        short,longer=(a,b) if len(units[a])<len(units[b]) else (b,a)
        j=location.annotated.indices(units[short],units[longer],audit)
        assert len(j)==1 and longer not in eligible[short]
        assert not location.annotated.prior.deletions(units[short],units[longer],audit)
        eligible[short][longer]=(widths[longer],j[0])
    return eligible


def summarize_site(weights,where,readiness,audit):
    if audit:
        support=sorted(set(where.values()))
        mass={j:sum(w for x,w in weights.items() if where[x]==j) for j in support}
    else:
        mass=Counter()
        for w,p in weights.items():
            mass[where[w]]+=p
    assert sum(mass.values())==Q and min(mass.values())>0
    assert all(j<len(readiness[0]) for j in mass)
    ref,rep,ins=readiness
    arms=[{j:F(p,Q) for j,p in mass.items()}]
    for prior in (rep,ins):
        w={j:p*prior[j]/ref[j] for j,p in mass.items()}
        total=sum(w.values())
        arms.append({j:u/total for j,u in w.items()})
    assert all(sum(a.values())==1 and min(a.values())>0 for a in arms)
    return arms


def part(target,donors,fit,assumptions,encoded,estimators,audit,budget):
    output={}
    for m,n,choices in opportunities.slices(target,donors,fit,assumptions,audit):
        eligible=assumptions[m][1]
        model,table,known=estimators[m]
        count=0
        multi_word=0
        entries=[]
        occurrences=Counter()
        for short,actual,options,weights in choices:
            assert options=={y:eligible[short][y][1] for y in weights}
            num=actual.total()
            count+=num
            multi_word+=num*(len(options)>1)
            route=encoded[m][short]
            if route not in known:
                known[route]=historical.salience(model,table,route)
            arms=summarize_site(weights,options,known[route],audit)
            number=len(arms[0])
            active=[arms[a]!=arms[b] for a,b in CONTRASTS]
            by_site=Counter()
            for longer,k in actual.items():
                by_site[options[longer]]+=k
            assert num==by_site.total()
            for j,k in sorted(by_site.items()):
                record=[k,j,number,active,[float(a[j]) for a in arms]]
                assert min(record[4])>0 and (number!=1 or record[4]==[1,1,1])
                occurrences[j]+=k
                if number>=2:
                    entries.append(record)
            budget()
        assert count==occurrences.total()
        output[m]=dict(pairs=n,events=count,multi_word=multi_word,choices=entries,
                       sites=dict(sorted(occurrences.items())))
    assert len({p["pairs"] for p in output.values()})<=1
    return output


def assess(ledger,m,seed,audit):
    groups={}
    total,events,multi_word=0,0,0
    for g,pages in ledger.items():
        rows=[r[m] for ps in pages.values() for r in ps]
        total+=sum(p["pairs"] for p in rows)
        events+=sum(p["events"] for p in rows)
        multi_word+=sum(p["multi_word"] for p in rows)
        chosen=[r for p in rows for r in p["choices"]]
        n=sum(r[0] for r in chosen)
        if n:
            groups[g]=dict(choices=n,informative=[sum(r[0] for r in chosen if r[3][i]) for i in range(3)],
                gain=[fsum(r[0]*log2(r[4][a]/r[4][b]) for r in chosen)/n for a,b in CONTRASTS])
    tests={}
    for i,name in enumerate(NAMES):
        support=dict(choices=sum(p["choices"] for p in groups.values()),groups=len(groups),
            informative=sum(p["informative"][i] for p in groups.values()),
            informative_groups=sum(p["informative"][i]>0 for p in groups.values()))
        support["passes"]=(support["choices"]>=100 and support["groups"]>=20
                          and support["informative"]>=50 and support["informative_groups"]>=15)
        row=tests[name]=dict(support=support,status="UNASSESSABLE")
        if support["passes"]:
            values={g:[F(x["gain"][i])]*2 for g,x in groups.items()}
            effect=roles.statistic(values,seed+i,audit,MARGIN)
            row.update(status=previous.replacement.decision(effect),effect=effect)
    primary=[tests[name]["status"] for name in ("REPLACE_BASE","REPLACE_INSERT")]
    status=("SITE_SIGNAL" if all(x=="POSITIVE" for x in primary) else "REPLACEMENT_LOSES" if "NEGATIVE" in primary
            else "UNASSESSABLE" if "UNASSESSABLE" in primary else "OPEN")
    return dict(groups=groups,tests=tests,status=status,pairs=total,events=events,multi_word=multi_word)



def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    output={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        pages=defaultdict(lambda:defaultdict(list))
        for locus,row in sorted(entries[v].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
            pages[row["group"]][row["page"]].extend(ref.half.span(locus,row["tokens"]))
        typed={w:tuple(w) for w in canonical}
        widths={w:(len(typed[w]),len(u)) for w,u in canonical.items()}
        alpha={s:chr(0xe000+i) for i,s in enumerate(sorted({u for w in canonical.values() for u in w}))}
        encoded=dict(TYPED={w:w for w in canonical},
                     CANONICAL={w:"".join(alpha[u] for u in word) for w,word in canonical.items()})
        assert len(set(encoded["CANONICAL"].values()))==len(canonical)
        fits,ledger={},{}
        for f in sorted({folds[g] for g in pages}):
            fit=ref.hidden.WidthFit([r for g,b in pages.items() if folds[g]!=f for ws in b.values() for r in ws])
            words=sorted(fit.familiar)
            old,meta=bridge.graph_pair(words,canonical,alpha,audit)
            assumptions,estimators={},{}
            shape={}
            for m,units in zip(MAPS,(typed,canonical),strict=True):
                graph=spans.new_graph(old[m],words,units,audit,budget)
                choices=held_graph(graph,units,widths,audit)
                assumptions[m]=choices,choices
                inventory=[encoded[m][w] for w in words]
                model=historical.previous.fit(inventory,audit,budget)
                estimators[m]=model,historical.site_fit(model,audit,budget),{}
                shape[m]=dict(shorter_types=len(choices),edges=sum(len(w) for w in choices.values()),
                              blinded_types=len(model[0]),type_sha=sha256(encode(sorted(model[0]))).hexdigest())
            fits[str(f)]=meta|dict(held_graphs=shape)
            checkpoint(dict(stage="BLIND_SITE_FIT",view=v,fold=f,types=len(words)))
            for g,book in sorted(pages.items()):
                if folds[g]!=f:
                    continue
                dest=ledger[g]={}
                for p,row in book.items():
                    parities=ref.parity.divide(row,audit)
                    familiar=[previous.replacement.admit(side,fit,False) for side in parities]
                    dest[p]=[part(side,familiar[1-i],fit,assumptions,encoded,estimators,audit,budget)
                             for i,side in enumerate(familiar)]
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,fold=f,pages=len(book)))
        panels={}
        for i,m in enumerate(MAPS):
            pane=panels[m]=assess(ledger,m,2048000+100*vi+10*i,audit)
            if not owned:
                assert (pane["pairs"],pane["events"])==previous.ANCHORS[vi][i]
                assert pane["multi_word"]==MULTI_WORD[vi][i]
        output[v]=dict(ledger=ledger,panels=panels,fits=fits)
    states=[p["status"] for view in output.values() for p in view["panels"].values()]
    outcome=(states[0] if len(set(states))==1 else "UNASSESSABLE" if "UNASSESSABLE" in states else "OPEN")
    return dict(outcome=outcome,views=output,source_policy_counts=policy,protected_access=False)



def qualify():
    words=("qax","cbax","dtax","qcdx","qabd")
    units={c:tuple(c) for c in words}
    widths={c:(len(c),len(c)) for c in words}
    g=bridge.graph_from(([],[],[("qax",w) for w in words[1:]]))
    truth={"cbax":0,"dtax":0,"qcdx":1,"qabd":2}
    weights={w:Q//4 for w in words[1:]}
    readiness=(tuple([F(1,3)]*3),(F(1,8),F(3,4),F(1,8)),(F(3,4),F(1,8),F(1,8)))
    for audit in (False,True):
        found=held_graph(g,units,widths,audit)
        assert found=={"qax":{w:((4,4),p) for w,p in truth.items()}}
        base_,replace,insert=summarize_site(weights,truth,readiness,audit)
        assert list(base_.values())==[F(1,2),F(1,4),F(1,4)]
        assert replace[1]>base_[1]>insert[1]
        for law in (base_,replace,insert):
            whole={w:law[j]*F(weights[w],sum(v for y,v in weights.items() if truth[y]==j))
                   for w,j in truth.items()}
            assert sum(whole.values())==1
            assert all(whole[w]/F(weights[w],Q)==law[j]/base_[j] for w,j in truth.items())
        single=summarize_site({"cbax":Q},{"cbax":0},readiness,audit)
        assert single==[{0:F(1)}]*3
        fake=dict(pairs=1000,events=5,multi_word=5,choices=[[5,1,3,[True,True,True],[.25,.60,.10]]],
                  sites={1:5})
        roster={str(p):{"p":[{"TYPED":fake}]} for p in range(30)}
        assert assess(roster,"TYPED",2048000,audit)["status"]=="SITE_SIGNAL"
        assert assess({},"TYPED",2048000,audit)["status"]=="UNASSESSABLE"



def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 764 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in previous.fixture():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(x["events"]>=50 for v in result["views"].values()
                   for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["unique site and separate word outcomes, exact normalized site law",
                "known replacement versus matched insertion cue and one-site neutrality",
                "complete normal-path invented archive passes and real receipt"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"] == "PASS"
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{p}"], cwd=ROOT)).hexdigest() == base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
