"""Compare fragment preferences relative to exact baseline choice opportunities."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import log2
from pathlib import Path
from hashlib import sha256
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2037 as prior

spans,bridge,base,page,encode=prior.spans,prior.bridge,prior.base,prior.page,prior.encode
ref,markers,roles=prior.ref,prior.markers,prior.roles
SOURCE,VIEWS,MAPS=prior.SOURCE,prior.VIEWS,prior.MAPS
Q=bridge.bound.fitpack.Q
OUT="results/E2038"
REG="data/metadata/E2038_registration.json"
PROTOCOL="experiments/E2038_BASELINE_FRAGMENT_EXPOSURE_PROTOCOL.md"
CODE="tools/E2038.py"
HARD_SECONDS=720
STRENGTH=20
NAMES=("FACTOR_BASE","PAIR_BASE","PAIR_FACTOR","FACTOR_PAIR")


def slices(target, donors, fit, assumptions, audit):
    counts=defaultdict(Counter)
    for row in donors:
        counts[row.cell[:2]][row.word]+=1
    packed={}
    blend={}
    for m,(graph,eligible) in assumptions.items():
        n,events=prior.count_pairs(target,graph,audit)
        observed=defaultdict(Counter)
        for (short,longer,_,role),amount in events.items():
            scope=(short,role,eligible[short][longer][0])
            observed[scope][longer]+=amount
        choices=[]
        for (short,role,widths),actual in sorted(observed.items()):
            group=eligible[short]
            options={w:sites for w,(q,sites) in group.items() if q==widths}
            assert actual.keys()<=options.keys()
            key=(m,short,role,widths)
            if key not in packed:
                cell=(widths[0],role)
                b=fit.fit(cell,audit)[0]
                local=counts[cell]
                if audit:
                    if cell not in blend:
                        blend[cell]=ref.full.blend(b,local,local.total(),True)
                    unnormalized={w:blend[cell][w] for w in options}
                else:
                    unnormalized={w:STRENGTH*b[w]+local[w] for w in options}
                total=sum(unnormalized.values())
                packed[key]=bridge.bound.fitpack.integer_law({w:p/total for w,p in unnormalized.items()},audit)
                assert min(packed[key].values())>0
            choices.append((short,actual,options,packed[key]))
        assert sum(x[1].total() for x in choices)==events.total()
        yield m,n,choices


class Exposure:
    def __init__(self):
        self.by_short=defaultdict(lambda:(Counter(),Counter()))
        self.total=Counter(),Counter()
        self.models={}

    def add(self, short, actual, options, probabilities):
        counts,expected=self.by_short[short]
        mass=actual.total()
        assert probabilities.keys()==options.keys() and sum(probabilities.values())==Q
        for longer,labels in options.items():
            y=F(actual[longer],len(labels))
            x=F(mass*probabilities[longer],Q*len(labels))
            for key in labels:
                counts[key]+=y
                expected[key]+=x

    def seal(self):
        for observed,wanted in self.by_short.values():
            assert observed.total()==wanted.total()
            for all_,by_form in zip(self.total,(observed,wanted),strict=True):
                all_.update(by_form)
        o,e=self.total
        assert o.total()==e.total()
        assert all(x>=0 and e[k]>0 for k,x in o.items())

    def parameters(self, shorter):
        if shorter not in self.models:
            O,E=self.total
            local_o,local_e=self.by_short.get(shorter,(Counter(),Counter()))
            o=Counter({k:r-local_o[k] for k,r in O.items()})
            e=Counter({k:r-local_e[k] for k,r in E.items()})
            assert all(0<=n and (not n or e[k]>0) for k,n in o.items())
            assert o.total()==e.total()
            output_o,output_e,input_o=Counter(),Counter(),Counter()
            for k,events in e.items():
                u,v=k
                output_o[v]+=o[k]
                output_e[v]+=events
                input_o[u]+=o[k]
            gain_v=defaultdict(lambda:F(1),{v:(output_o[v]+STRENGTH)/(n+STRENGTH) for v,n in output_e.items()})
            adjusted=Counter()
            for (u,v),n in e.items():
                adjusted[u]+=gain_v[v]*n
            gain_u=defaultdict(lambda:F(1),{u:(input_o[u]+STRENGTH)/(r+STRENGTH) for u,r in adjusted.items()})
            self.models[shorter]=(o,e,gain_u,gain_v)
        return self.models[shorter]

    def factors(self, shorter, key):
        o,e,u,v=self.parameters(shorter)
        a,b=key
        indep=u[a]*v[b]
        both=(o[key]+STRENGTH*indep)/(e[key]+STRENGTH)
        return indep,both


def forecast(short, options, q, model):
    factor,paired={},{}
    for y,labels in options.items():
        amplitudes=[model.factors(short,k) for k in labels]
        factor[y]=q[y]*sum(a for a,b in amplitudes)/len(labels)
        paired[y]=q[y]*sum(b for a,b in amplitudes)/len(labels)
    outputs=[{w:F(n,Q) for w,n in q.items()}]
    for law in (factor,paired):
        total=sum(law.values())
        outputs.append({w:p/total for w,p in law.items()})
    assert all(sum(law.values())==1 and min(law.values())>0 for law in outputs)
    return outputs


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        mappings,inverse={},{}
        pages=defaultdict(lambda:defaultdict(list))
        for locus,row in sorted(entries[v].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),mappings,inverse)
            pages[row["group"]][row["page"]].extend(ref.half.span(locus,row["tokens"]))
        typed={w:tuple(w) for w in mappings}
        widths={w:(len(w),len(c)) for w,c in mappings.items()}
        alphabet={c:chr(0xe000+i) for i,c in enumerate(sorted({a for w in mappings.values() for a in w}))}
        frames={g:{p:ref.parity.divide(row,audit) for p,row in book.items()} for g,book in pages.items()}
        ledgers,metadata={},{}
        for f in sorted({folds[g] for g in pages}):
            train={g for g in pages if folds[g]!=f}
            fit=ref.hidden.WidthFit([r for g,b in pages.items() if g in train for row in b.values() for r in row])
            words=sorted(fit.familiar)
            old,fig=bridge.graph_pair(words,mappings,alphabet,audit)
            assumptions={}
            for m,units in zip(MAPS,(typed,mappings),strict=True):
                graph=spans.new_graph(old[m],words,units,audit,budget)
                directed,_,_=prior.shape_graph(graph,units,widths,audit)
                indexed={s:{l:(widths[l],sites) for l,sites in neighbors.items()} for s,neighbors in directed.items()}
                assumptions[m]=directed,indexed
            learned={m:Exposure() for m in MAPS}
            for g in sorted(train):
                for p,halves in frames[g].items():
                    sides=[prior.replacement.admit(x,fit,False) for x in halves]
                    for i,target in enumerate(sides):
                        for m,_,queries in slices(target,sides[1-i],fit,assumptions,audit):
                            for short,actual,options,q in queries:
                                learned[m].add(short,actual,options,q)
                    budget()
            for model in learned.values():
                model.seal()
            metadata[str(f)]=fig|dict(training_groups=sorted(train),
                observation={m:str(model.total[0].total()) for m,model in learned.items()},
                exposure={m:str(model.total[1].total()) for m,model in learned.items()})
            checkpoint(dict(view=v,stage="EXPOSURE_TABLES",fold=f,types=len(words)))
            for g,book in sorted(frames.items()):
                if folds[g]!=f:
                    continue
                dest=ledgers[g]={}
                for p,halves in book.items():
                    dest[p]=[]
                    sides=[prior.replacement.admit(x,fit,False) for x in halves]
                    for i,target in enumerate(sides):
                        part={}
                        for m,n,queries in slices(target,sides[1-i],fit,assumptions,audit):
                            rows=[]
                            for short,actual,options,q in queries:
                                basis,factor,paired=forecast(short,options,q,learned[m])
                                rows.extend([amount,len(options),int(factor!=paired),
                                           float(basis[w]),float(factor[w]),float(paired[w]),len(options[w])]
                                            for w,amount in sorted(actual.items()))
                            part[m]=dict(pairs=n,events=sum(r[0] for r in rows),records=rows)
                        assert part[MAPS[0]]["pairs"]==part[MAPS[1]]["pairs"]
                        dest[p].append(part)
                        budget()
                checkpoint(dict(view=v,stage="GROUP_COMPLETE",group=g,fold=f,pages=len(book)))
        panels={}
        for mi,m in enumerate(MAPS):
            panel=prior.assess(ledgers,m,2038000+100*vi+10*mi,audit)
            if "effects" in panel:
                panel["effects"]=dict(zip(NAMES,panel["effects"].values(),strict=True))
            panel["status"]="FACTOR" if panel["status"]=="OUTPUT" else panel["status"]
            if not owned:
                assert tuple(panel["support"][k] for k in ("pairs","observed"))==prior.ANCHORS[vi][mi]
            panels[m]=panel
        views[v]=dict(panels=panels,ledger=ledgers,fits=metadata)
    statuses=[p["status"] for v in views.values() for p in v["panels"].values()]
    if "UNASSESSABLE" in statuses:
        outcome="UNASSESSABLE"
    elif set(statuses)=={"PAIR"}:
        outcome="JOINT_PREFERENCE"
    elif set(statuses)=={"FACTOR"}:
        outcome="SEPARATE_PREFERENCES"
    else:
        outcome="OPEN"
    return dict(outcome=outcome,views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    def construct(rows, short_name="excluded"):
        e=Exposure()
        for i,(u,amount,denom) in enumerate(rows):
            options={"long-a":((u,("x","y")),),"long-b":((u,("z","w")),)}
            q={"long-a":denom,"long-b":Q-denom}
            e.add(short_name if i==len(rows)-1 else f"other-{i}",Counter(
                {"long-a":amount[0],"long-b":amount[1]}),options,q)
        e.seal()
        return e
    opt={"long-a":(("a",("x","y")),),"long-b":(("a",("z","w")),)}
    q={"long-a":Q//2,"long-b":Q//2}
    null=construct([("a",(90,10),9*Q//10),("d",(90,10),9*Q//10),("a",(0,1000),Q//2)])
    assert len({tuple(d.items()) for d in forecast("excluded",opt,q,null)})==1
    different=construct([("a",(80,20),Q//2),("d",(20,80),Q//2),("a",(0,1000),Q//2)])
    b,c,j=forecast("excluded",opt,q,different)
    assert b==c and j["long-a"]==F(5,7) and j["long-b"]==F(2,7)
    independent=construct([("a",(15000,5000),Q//2),("d",(15000,5000),Q//2),("a",(0,1000),Q//2)])
    b,c,j=forecast("excluded",opt,q,independent)
    expected={"long-a":F(30020,20020),"long-b":F(10020,20020)}
    assert c=={w:d/2 for w,d in expected.items()}
    assert j=={w:(obs+20*expected[w])/20040 for w,obs in (("long-a",15000),("long-b",5000))}
    assert c["long-a"]>b["long-a"] and all(abs(log2(j[w]/c[w]))<.01 for w in c)
    tied=Exposure()
    opt={"b":(("a",("x","y")),("c",("z","w"))),"c":(("a",("x","y")),)}
    tied.add("short",Counter(b=1,c=1),opt,{"b":Q//2,"c":Q//2})
    tied.seal()
    assert tied.total[0]==tied.total[1]=={("a",("x","y")):F(3,2),("c",("z","w")):F(1,2)}
    assert all(o=={"b":F(1,2),"c":F(1,2)} for o in forecast("short",opt,{"b":Q//2,"c":Q//2},tied))
    versions={"TYPED":({"uav":{"ubcv":True,"uefv":True}},
        {"uav":{"ubcv":((4,4),(("a",("b","c")),)),"uefv":((4,4),(("a",("e","f")),))}}),
        "CANONICAL":({"uav":{"ubcv":True}},
        {"uav":{"ubcv":((4,4),(("a",("b","c")),))}})}
    sandbox=ref.hidden.WidthFit([r for i,line in enumerate((("uav","a","ubcv"),("uefv","uav","a")))
                                  for r in ref.half.span(f"toy.{i+1}",line)])
    records=[r for i,line in enumerate((("uav","a","ubcv"),("uefv","uav","a")))
             for r in ref.half.span(f"toy.{i+1}",line)]
    producer=list(slices(records,[],sandbox,versions,False))
    assert producer==list(slices(records,[],sandbox,versions,True))
    assert [len(x[2][0][3]) for x in producer]==[2,1]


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
        if peak >= 768 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 8 * 1024**2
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
            for r,split,folds in prior.fixture():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(x["support"]["passes"] for v in result["views"].values() for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact exposure, normalized laws and cross-map support checks","null, independent and planted joint rules with short-source exclusion",
                                "real producer receipt and decision branches","both full invented record and scoring paths"]))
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
