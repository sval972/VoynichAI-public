"""Compare normalized edit-site predictions at witnessed interrupted variants."""
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from math import fsum,log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2172 as variant

redraw,floor=variant.redraw,variant.floor
SOURCE,VIEWS,HARD_SECONDS=floor.SOURCE,floor.VIEWS,floor.HARD_SECONDS
base,page,encode,markers=floor.base,floor.page,floor.encode,floor.markers
OUT="results/E2177"
REG="data/metadata/E2177_registration.json"
PROTOCOL="experiments/E2177_INTERRUPTED_EDIT_SITE_PROTOCOL.md"
CODE="tools/E2177.py"
MODELS=("MASS","ONE_STEP","UNIFORM")
COMPARISONS=(("ONE_STEP_OVER_MASS",1,0),("UNIFORM_OVER_MASS",2,0),("UNIFORM_OVER_ONE_STEP",2,1))
PANELS=("ACTIVE","FULL","WITHIN_LINE","UNFAMILIAR")
LIMITS={"ACTIVE":(40,14),"FULL":(45,15),"WITHIN_LINE":(25,10),"UNFAMILIAR":(18,8)}
MARGIN=Fraction(1,50)


def site_words(word,i,alphabet,audit):
    target=redraw.shape(word)
    if audit:
        forms=("".join(c if n==i else x for n,x in enumerate(word))
               for c in alphabet if c!=word[i])
        return tuple(v for v in forms if redraw.shape(v)==target)
    length,q,y=target
    valid=(x for x in alphabet if x!=word[i]
           and (i!=0 or (x=="q")==q) and (i!=length-1 or (x=="y")==y))
    return tuple(word[:i]+c+word[i+1:] for c in valid)


def distributions(p,variants):
    assert p>0. and variants
    n=sum(x>0. for x in variants)
    diff=fsum(variants)
    rates=[x/(p+x) for x in variants]
    total=fsum(rates)
    assert n and diff>0. and total>0.
    laws=([x/diff for x in variants],[x/total for x in rates],[int(x>0.)/n for x in variants])
    assert all(abs(fsum(x)-1.)<1e-12 for x in laws)
    return laws


def fitting(q,mask,stock,audit,budget):
    alphabet=tuple(sorted(floor.grouped.ALPHABET))

    @lru_cache(maxsize=4000)
    def design(anchor,role):
        p,b=q(anchor,role)
        choices=[site_words(anchor,i,alphabet,audit) for i in range(len(anchor))]
        masses=[fsum(q(k,role)[0] for k in values) for values in choices]
        assert p+fsum(masses)<=b*(1.+1e-9)
        masked=mask(anchor,role)
        deviation=max(abs((p+a)-d)/b for a,d in zip(masses,masked[-1],strict=True))
        assert deviation<=2e-10
        site_laws=distributions(p,masses)
        budget()
        return p,b,tuple(map(len,choices)),masses,site_laws,deviation

    def word_score(anchor,target,role,site):
        p,b,counts,masses,laws,delta=design(anchor,role)
        z,b1=q(target,role)
        assert abs(b1-b)<1e-10 and z<=masses[site]+1e-12
        probabilities=[r[site]*z/masses[site] for r in laws]
        assert all(0.<x<=1.+1e-10 for x in probabilities)
        active=sum(x>0. for x in masses)>=2 and max(
            max(v)-min(v) for v in zip(*laws,strict=True))>1e-8
        return dict(anchor_mass=p,shape_mass=b,word_mass=z,site=site,site_counts=counts,
                    site_masses=masses,site_probabilities=laws,
                    word_bits=[log2(min(1.,x)) for x in probabilities],
                    active=active,unfamiliar=target not in stock,mask_delta=delta)
    return word_score


def page_record(rows,score,audit,budget):
    counts=Counter()
    cases=[]
    for x,y,z in floor.combinations_at_page(rows,audit):
        a,b,c=(r["word"] for r in (x,y,z))
        counts["windows"]+=1
        if redraw.shape(a)!=redraw.shape(c) or redraw.shape(a)==redraw.shape(b):
            continue
        counts["returns"]+=1
        if a==c:
            counts["exact"]+=1
            continue
        site=redraw.change_site(a,c,audit)
        if site is None:
            continue
        counts["distinct"]+=1
        detail=score(a,c,z["role"],site)
        detail["within_line"]=x["locus"]==z["locus"]
        key=tuple((r["locus"],r["i"]) for r in (x,y,z))
        cases.append((key,detail))
        budget()
    cases.sort(key=lambda x:x[0])
    return dict(words=len(rows),counts=dict(counts),rows=[d for _,d in cases],
        identity_sha256=sha256(encode([k for k,_ in cases])).hexdigest())


def choose(row,panel):
    if panel=="FULL":
        return True
    if panel=="ACTIVE":
        return row["active"]
    flag={"WITHIN_LINE":"within_line","UNFAMILIAR":"unfamiliar"}[panel]
    return row["active"] and row[flag]


def assess(book,panel,seed,audit):
    work={g:[r for p in pages.values() for r in p["rows"] if choose(r,panel)]
          for g,pages in book.items()}
    eligible={g:r for g,r in work.items() if r}
    slots=sum(map(len,eligible.values()))
    ok=slots>=LIMITS[panel][0] and len(eligible)>=LIMITS[panel][1]
    tests={}
    for j,(name,a,b) in enumerate(COMPARISONS):
        all_rates={g:fsum(r["word_bits"][a]-r["word_bits"][b] for r in rows)/len(rows)
                   for g,rows in eligible.items()}
        tests[name]=floor.memory.infer(all_rates,seed+j,audit,MARGIN) if ok else dict(status="UNASSESSABLE")
    shape=Counter(len(r["site_masses"]) for rr in eligible.values() for r in rr)
    changed=Counter("EDGE" if r["site"] in (0,len(r["site_masses"])-1) else "INTERIOR"
                    for rr in eligible.values() for r in rr)
    return dict(support=dict(slots=slots,groups=len(eligible),passes=ok),
                comparisons=tests,widths=dict(sorted(shape.items())),sites=dict(changed))


def verdict(views):
    panels=[v["panels"]["ACTIVE"] for v in views.values()]
    if any(not p["support"]["passes"] for p in panels):
        return "UNASSESSABLE_ACTIVE"
    names=[tuple(p["comparisons"][name]["status"] for name,_,_ in COMPARISONS) for p in panels]
    for label,match in (("MASS_SITE_MODEL_FAVORED",("NEGATIVE","NEGATIVE",None)),
                        ("ONE_STEP_SITE_MODEL_FAVORED",("POSITIVE",None,"NEGATIVE")),
                        ("UNIFORM_SITE_MODEL_FAVORED",(None,"POSITIVE","POSITIVE")),
                        ("PRACTICALLY_EQUIVALENT",("EQUIVALENT",)*3)):
        if all(all(want is None or got==want for got,want in zip(states,match,strict=True)) for states in names):
            return label
    return "OPEN_OR_MIXED"

def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    assert floor.grouped.prior.whole.prior.prefix.role.__module__=="tools.E1711"
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    original=floor.grouped.input_rows(raw,entries,audit,budget)
    views={}
    for i,v in enumerate(VIEWS):
        rows=original[v]
        assert len(rows)==(5000,12676)[i]
        groups=defaultdict(lambda:defaultdict(list))
        for r in rows:
            groups[r["group"]][r["page"]].append(r)
        book,fits={},{}
        for f in range(5):
            reserve=(f+1)%5
            train_groups={g for g in groups if folds[g] not in (f,reserve)}
            reserved={g for g in groups if folds[g]==reserve}
            held={g for g in groups if folds[g]==f}
            assert train_groups and reserved and held
            train=[r for r in rows if r["group"] in train_groups]
            q,masked,stock,proof=redraw.fitted(train,audit,budget)
            mass=variant.check_fit(q,masked,train,budget)
            score=fitting(q,masked,stock,audit,budget)
            fits[str(f)]=dict(train=sorted(train_groups),reserved=sorted(reserved),held=sorted(held),
                              train_words=len(train),proof=proof,probes=mass)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=f,groups=len(train_groups)))
            for g in sorted(held):
                book[g]={p:page_record(rs,score,audit,budget) for p,rs in sorted(groups[g].items())}
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(groups[g])))
        assert set(book)==set(groups)
        count=Counter()
        for material in book.values():
            for p in material.values():
                count.update(p["counts"])
        if not owned:
            assert tuple(count[k] for k in ("windows","returns","exact","distinct"))==(
                ((4514,315,44,64),(12121,936,129,170))[i])
        panels={k:assess(book,k,2177000+1000*i+100*j,audit) for j,k in enumerate(PANELS)}
        views[v]=dict(words=len(rows),counts=dict(count),fits=fits,ledger=book,panels=panels)
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    from itertools import product

    floor.qualify()
    alphabet=tuple("abqy")
    checked=0
    for n in range(1,5):
        for letters in product(alphabet,repeat=n):
            word="".join(letters)
            for i in range(n):
                a,b=(site_words(word,i,alphabet,audit) for audit in (False,True))
                assert a==b
                checked+=1
    assert checked==1252
    toy=distributions(.2,[0.,.01,.20,.05])
    assert toy[2]==[0.,1/3,1/3,1/3] and 0.<toy[0][1]<toy[1][1]<toy[2][1]
    assert 0.<toy[2][2]<toy[1][2]<toy[0][2]
    assert distributions(.2,[0.,.3,0.])==([0.,1.,0.],[0.,1.,0.],[0.,1.,0.])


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


def fixture():
    role=floor.grouped.prior.whole.prior.prefix.role
    letters="abcdefghijklmnopqrstuvwxyz"
    code=dict(zip(letters,("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in variant.fixture():
        line=int(row["locus_id"].rsplit(".",1)[-1])
        words,units,spans=(row[k].copy() for k in ("tokens","units","spans"))
        count=0
        for i,w in enumerate(words[1:],1):
            if role(i,len(words))!="INTERIOR":
                continue
            count+=1
            if count!=3 or line%2 or redraw.change_site(words[i-2],w,False) is None:
                continue
            anchor=words[i-2]
            if anchor.startswith("q"):
                continue
            sign="b" if anchor.startswith("a") else "a"
            w=sign+anchor[1:]
            raw=[code[c] for c in w]
            words[i],units[i]=w,raw
            spans[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(raw)]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def owned():
    folder=OUT+"/owned/"+str(time.time_ns())
    base.write(folder+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        qualify()
        p=folder+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,split,folds,folder,False,"0"*40,True)
        floor.verify_producer_receipt(folder,"0"*40,p)
        receipt=run_once(p,digest,split,folds,folder,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        r=base.readgz(folder+"/producer.json.gz")
        assert all(p["panels"]["ACTIVE"]["support"]["passes"] for p in r["views"].values())
        assert all(len({row["site"] for g in v["ledger"].values() for p in g.values() for row in p["rows"]})>=2
                   for v in r["views"].values())
    except BaseException as error:
        base.write(folder+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(folder+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,checks=[
        "finite sites, sign flags and normalized conditional replacements",
        "full invented original-role paths with active distinct site forecasts",
        "independent direct Q masses equal the exact masked law"]))
    print(folder+"/qualification.json")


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
        floor.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
