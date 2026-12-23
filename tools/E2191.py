"""Compare shared and independent earlier-line donor identities."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from math import comb, fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2160 as joint, E2170 as line

base,page,encode,markers=joint.base,joint.page,joint.encode,joint.markers
SOURCE,VIEWS,HARD_SECONDS=joint.SOURCE,joint.VIEWS,joint.HARD_SECONDS
OUT="results/E2191"
REG="data/metadata/E2191_registration.json"
PROTOCOL="experiments/E2191_SHARED_LINE_DONOR_PROTOCOL.md"
CODE="tools/E2191.py"
GRID=(0.,.001,.004,.016,.064,.256,.512)
MODELS=("FRESH","INDEPENDENT","SHARED")
PANELS={"FULL":(1000,20),"ACTIVE":(500,15),"UNFAMILIAR":(150,15),"FAMILIAR":(150,15)}
MARGIN=.02


def logsum(values,audit):
    top=max(values)
    terms=[2**(z-top) for z in values]
    return top+log2(fsum(terms[::-1]) if audit else sum(terms))


def sequential(actual,qs,donors,t,audit):
    """Score each observed word using the past donor posterior."""
    fresh=tuple(map(log2,qs))
    if not donors or t==0.:
        return tuple((x,x,x) for x in fresh)
    n=len(donors)
    weights=[-log2(n)]*n
    prefix=[-log2(n)]*n
    last_normal=0.
    result=[]
    for i,(word,q) in enumerate(zip(actual,qs,strict=True)):
        probabilities=[(1-t)*q+t*int(d[i]==word) for d in donors]
        independent=(1-t)*q+t*sum(d[i]==word for d in donors)/n
        if audit:
            prefix=[a+log2(b) for a,b in zip(prefix,probabilities,strict=True)]
            normal=logsum(prefix,True)
            shared=normal-last_normal
            last_normal=normal
        else:
            terms=[a+log2(b) for a,b in zip(weights,probabilities,strict=True)]
            shared=logsum(terms,False)
            weights=[v-shared for v in terms]
            assert abs(fsum(2**x for x in weights)-1.)<1e-12
        result.append((log2(q),log2(independent),shared))
    direct=logsum([-log2(n)+fsum(log2((1-t)*q+t*int(d[i]==w))
                         for i,(w,q) in enumerate(zip(actual,qs,strict=True))) for d in donors],audit)
    assert abs(fsum(z[2] for z in result)-direct)<1e-9
    return tuple(result)


def pair_sum(values,audit):
    prefix=[]
    products=[]
    for value in (values[::-1] if audit else values):
        products.append(value*fsum(prefix))
        prefix.append(value)
    return fsum(products)


def response(donors):
    return len(donors)>=2 and sum(len({d[i] for d in donors})>1 for i in range(len(donors[0])))>=2


def matching_statistic(actual,roles,donors,q,t,audit):
    k,n=len(actual),len(donors)
    assert k>=2 and response(donors)
    scale=comb(k,2)
    observed=fsum(comb(sum(a==b for a,b in zip(actual,d,strict=True)),2) for d in donors)/(n*scale)
    frequencies=[Counter(d[i] for d in donors) for i in range(k)]
    reference=[[],[],[]]
    for d in donors:
        qs=[q(word,role)[0] for word,role in zip(d,roles,strict=True)]
        independent=[(1-t)*p+t*frequencies[i][d[i]]/n for i,p in enumerate(qs)]
        reference[0].append(pair_sum(qs,audit)/scale)
        reference[1].append(pair_sum(independent,audit)/scale)
        shared=[]
        for latent in donors:
            probs=[(1-t)*p+t*int(d[i]==latent[i]) for i,p in enumerate(qs)]
            shared.append(pair_sum(probs,audit)/scale)
        reference[2].append(fsum(shared)/n)
    expected=[fsum(x)/n for x in reference]
    assert 0<=observed<=1 and all(0<=x<=1+1e-10 for x in expected)
    return [observed,*expected]


def ordered_lines(rows,audit):
    groups=line.by_line(rows,audit)
    return [body for _,body in sorted(groups.items(),key=lambda v:(v[0][0],v[1][0]["source_line_start"],v[0][1]))]


def group_record(rows,q,stock,t,audit,budget,diagnostics=True):
    pools=defaultdict(list)
    points=defaultdict(list)
    rates=[]
    identity=sha256()
    counts=Counter()
    for records in ordered_lines(rows,audit):
        page_id=records[0]["page"]
        words=tuple(r["word"] for r in records)
        roles=tuple(r["role"] for r in records)
        donors=pools[page_id,len(words)]
        responsive=response(donors)
        qs=[q(w,r)[0] for w,r in zip(words,roles,strict=True)]
        values=sequential(words,qs,donors,t,audit)
        assert len(words)==len(values)
        for w,z in zip(words,values,strict=True):
            for panel in ("FULL","FAMILIAR" if w in stock else "UNFAMILIAR"):
                points[panel].append(z)
            if responsive:
                points["ACTIVE"].append(z)
        counts["lines"]+=1
        counts["words"]+=len(words)
        counts["no_donors"]+=not donors
        counts["one_donor"]+=len(donors)==1
        counts["responsive"]+=responsive
        if responsive and diagnostics:
            rates.append(matching_statistic(words,roles,donors,q,t,audit))
        identity.update(encode([records[0]["locus"],roles,len(donors),responsive,
                               [sha256(w.encode("ascii")).hexdigest() for w in words]]))
        donors.append(words)
        budget()
    ps={p:dict(words=len(points[p]),sums=[fsum(z[i] for z in points[p]) for i in range(3)]) for p in PANELS}
    rate=dict(lines=len(rates),observed=fsum(x[0] for x in rates),
              expected=[fsum(x[i+1] for x in rates) for i in range(3)])
    return dict(counts=dict(counts),panels=ps,rate=rate,identity_sha256=identity.hexdigest())


def calibrate(groups,q,stock,audit,budget):
    scores=[]
    for t in GRID:
        book={g:group_record(rows,q,stock,t,audit,budget,False) for g,rows in sorted(groups.items())}
        scores.append(fsum((r["panels"]["FULL"]["sums"][1]-r["panels"]["FULL"]["sums"][0])
                           /r["panels"]["FULL"]["words"] for r in book.values())/len(book))
    support=dict(words=sum(len(rs) for rs in groups.values()),groups=len(groups))
    support["passes"]=support["words"]>=300 and support["groups"]>=6
    i=max(range(len(GRID)),key=lambda j:(scores[j],-j))
    return dict(support=support,scores=scores,strength=GRID[i])


def assess(book,panel,seed,audit):
    data={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["words"]}
    n=sum(r["words"] for r in data.values())
    minimum,ng=PANELS[panel]
    responsive=sum(r["counts"]["responsive"] for r in book.values())
    responsive_groups=sum(r["counts"]["responsive"]>0 for r in book.values())
    ok=n>=minimum and len(data)>=ng
    if panel=="FULL":
        ok=ok and responsive>=100 and responsive_groups>=15
    contrasts={}
    for i,(name,a,b) in enumerate((("SHARED_INDEPENDENT",2,1),("SHARED_FRESH",2,0),("INDEPENDENT_FRESH",1,0))):
        vals={g:(r["sums"][a]-r["sums"][b])/r["words"] for g,r in data.items()}
        contrasts[name]=joint.memory.infer(vals,seed+i,audit,MARGIN) if ok else dict(status="UNASSESSABLE")
    return dict(words=n,groups=len(data),responsive_lines=responsive,responsive_groups=responsive_groups,tests=contrasts)


def rates(book,seed,audit):
    data={g:r["rate"] for g,r in book.items() if r["rate"]["lines"]}
    n=sum(r["lines"] for r in data.values())
    tests={}
    for i,model in enumerate(MODELS):
        vals={g:(r["observed"]-r["expected"][i])/r["lines"] for g,r in data.items()}
        tests[model]=joint.memory.infer(vals,seed+i,audit,.002) if n>=100 and len(data)>=15 else dict(status="UNASSESSABLE")
    return dict(lines=n,groups=len(data),observed=fsum(r["observed"] for r in data.values()),
                expected=[fsum(r["expected"][i] for r in data.values()) for i in range(3)],tests=tests)


def verdict(views):
    states=[v["panels"]["FULL"]["tests"][k]["status"] for v in views.values()
            for k in ("SHARED_INDEPENDENT","SHARED_FRESH")]
    if "UNASSESSABLE" in states:
        return "UNASSESSABLE_SHARED_TEMPLATE"
    if all(x=="POSITIVE" for x in states):
        guards=[]
        for v in views.values():
            novel=v["panels"]["UNFAMILIAR"]["tests"]["SHARED_INDEPENDENT"]
            guards.append(novel["status"]!="UNASSESSABLE" and
                min(novel["effect"]["range"][0],novel["effect"]["deletion"][0])>-.02)
            guards.append(v["rate"]["tests"]["SHARED"]["status"]=="EQUIVALENT")
        return "SHARED_TEMPLATE_JOINT_ADEQUATE" if all(guards) else "PREDICTIVE_ONLY"
    equal=[v["panels"]["FULL"]["tests"]["SHARED_INDEPENDENT"]["status"] for v in views.values()]
    if equal==["EQUIVALENT","EQUIVALENT"]:
        return "SHARED_INDEPENDENT_EQUIVALENT"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material=joint.grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,view in enumerate(VIEWS):
        rows=material[view]
        assert len(rows)==(5000,12676)[vi]
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book,fits={},{}
        for fold in range(5):
            reserve=(fold+1)%5
            train={g for g in groups if folds[g] not in (fold,reserve)}
            cal={g for g in groups if folds[g]==reserve}
            held={g for g in groups if folds[g]==fold}
            assert train and cal and held and len(train|cal|held)==len(train)+len(cal)+len(held)
            build=[r for r in rows if r["group"] in train]
            q,stock,proof=joint.fitted(build,audit,budget)
            q=lru_cache(maxsize=16000)(q)
            choice=calibrate({g:groups[g] for g in cal},q,stock,audit,budget)
            fits[str(fold)]=dict(train=sorted(train),cal=sorted(cal),held=sorted(held),words=len(build),
                                base=proof,choice=choice)
            checkpoint(dict(stage="FIT_SEALED",view=view,fold=fold))
            if not choice["support"]["passes"]:
                return dict(outcome="UNASSESSABLE_CALIBRATION",views={view:dict(fits=fits)},
                            source_policy_counts=policy,protected_access=False)
            for g in sorted(held):
                book[g]=group_record(groups[g],q,stock,choice["strength"],audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=view,group=g))
        assert set(book)==set(groups)
        panels={p:assess(book,p,2191000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)}
        views[view]=dict(words=len(rows),fits=fits,ledger=book,panels=panels,rate=rates(book,2191500+1000*vi,audit))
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
                assert stream.tell()<1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json",dict(
                path=path,sha256=digest,role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path,digest,True)
            result = evaluate(raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise

def qualify():
    joint.qualify()
    checks=0
    alphabet=("a","b")
    roles=("SECOND","LAST")
    donors=(("a","a"),("b","b"))
    q=lambda w,r:(.5,.5)
    for strength in (0.,.001,.064,.512):
        densities=[]
        stats=[]
        for word in product(alphabet,repeat=2):
            qs=(.5,.5)
            results=[]
            for audit in (False,True):
                z=sequential(word,qs,donors,strength,audit)
                p=tuple(2**fsum(r[i] for r in z) for i in range(3))
                results.append(p)
                checks+=1
            assert all(abs(a-b)<1e-14 for a,b in zip(*results,strict=True))
            densities.append((word,results[0]))
            stats.append(matching_statistic(word,roles,donors,q,strength,False))
            assert stats[-1]==matching_statistic(word,roles,donors,q,strength,True)
        assert all(abs(fsum(p[i] for _,p in densities)-1)<1e-12 for i in range(3))
        for index in (0,1):
            for letter in alphabet:
                marginals=[fsum(p[i] for word,p in densities if word[index]==letter) for i in range(3)]
                assert all(abs(x-.5)<1e-12 for x in marginals)
        expected=stats[0][1:]
        enumerated=[fsum(p[i]*s[0] for (_,p),s in zip(densities,stats,strict=True)) for i in range(3)]
        assert all(abs(a-b)<1e-12 for a,b in zip(expected,enumerated,strict=True))
        checks+=1
    seen=sequential(("a","a"),(.5,.5),donors,.512,False)
    crossed=sequential(("a","b"),(.5,.5),donors,.512,True)
    assert fsum(z[2]-z[1] for z in seen)>.3
    assert fsum(z[2]-z[1] for z in crossed)<-.3
    for word in product(alphabet,repeat=3):
        for audit in (False,True):
            z=sequential(word,(.5,)*3,(("a","b","a"),),.256,audit)
            assert all(abs(a[1]-a[2])<1e-12 for a in z)
            checks+=1
    for audit in (False,True):
        z=sequential(("a",)*400+("b",)*400,(1e-40,)*800,
                     (("a",)*800,("b",)*800),.512,audit)
        assert all(all(abs(x)<1e9 for x in r) for r in z)
        checks+=1
    return checks


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        checks=qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row,split,folds in joint.owned_records():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        joint.verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS" and receipt["outcome"]!="UNASSESSABLE_CALIBRATION"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["panels"]["FULL"]["responsive_lines"]>=100 and
                   v["panels"]["FULL"]["responsive_groups"]>=15 for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,finite_checks=checks,checks=[
        "normalized shared and independent line densities with identical one-position marginals",
        "direct expected two-match statistic and planted coherent versus crossed donor evidence",
        "long log-posterior stress without underflow and exact single-donor identity",
        "both full source-schema causal donor pools, calibration and response support"]))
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
