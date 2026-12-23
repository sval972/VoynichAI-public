"""Compare shared and separate cross-page endpoint odds with identical page marginals."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import comb, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2034 as inventory, E2037 as invented, E2061 as pairing

base, page, encode = inventory.base, inventory.page, inventory.encode
bridge, markers = inventory.bridge, inventory.markers
SOURCE, VIEWS, MAPS = inventory.SOURCE, inventory.VIEWS, inventory.MAPS
OUT = "results/E2062"
REG = "data/metadata/E2062_registration.json"
PROTOCOL = "experiments/E2062_SHARED_ENDPOINT_TABLE_PROTOCOL.md"
CODE = "tools/E2062.py"
HARD_SECONDS = 240
SCALE = 10**12
NUMERIC_GUARD = F(1,10**8)
SHIFTS, MIXTURE = pairing.SHIFTS, pairing.MIXTURE


def condition(counts):
    a,b,c,d=counts
    row,other,column=a+b,c+d,a+c
    return a,row,other,column,max(0,column-other),min(row,column)


def laws(counts, odds, audit):
    a,row,other,column,lo,hi=condition(counts)
    if lo==hi:
        return None
    exact_obs=[]
    means=[]
    for shift in SHIFTS:
        skew=shift*odds
        num,den=skew.numerator,skew.denominator
        if audit:
            weights=[F(comb(row,lo)*comb(other,column-lo))]
            for i in range(lo,hi):
                weights.append(weights[-1]*F((row-i)*(column-i),(i+1)*(other-column+i+1))*skew)
        else:
            weights=[comb(row,i)*comb(other,column-i)*num**(i-lo)*den**(hi-i)
                     for i in range(lo,hi+1)]
        norm=sum(weights)
        exact_obs.append(F(weights[a-lo],norm))
        means.append(F(sum(i*w for i,w in enumerate(weights)),(hi-lo)*norm))
    return exact_obs,means,F(a-lo,hi-lo)


def marginal(terms):
    return sum(w*x for w,x in zip(MIXTURE,terms,strict=True))


def score(tables, audit):
    separate=prod(marginal(probs) for probs,_,_ in tables)
    if audit:
        posterior=list(MIXTURE)
        shared=F(1)
        for probs,_,_ in tables:
            raw=[w*p for w,p in zip(posterior,probs,strict=True)]
            likelihood=sum(raw)
            shared*=likelihood
            posterior=[w/likelihood for w in raw]
    else:
        shared=marginal([prod(x) for x in zip(*(t[0] for t in tables),strict=True)])
    ratio=shared/separate
    assert max(ratio.numerator.bit_length(),ratio.denominator.bit_length()) <= 2**20
    bits=log2(ratio.numerator)-log2(ratio.denominator)
    pairs=0
    observed=expected=F(0)
    for i,(_,means,x) in enumerate(tables):
        u=marginal(means)
        for _,other,y in tables[:i]:
            v=marginal(other)
            pairs+=1
            observed+=(x-u)*(y-v)
            cov=marginal([a*b for a,b in zip(means,other,strict=True)])-u*v
            assert cov>=0
            expected+=cov
    return [round(SCALE*bits),round(SCALE*observed),round(SCALE*expected),pairs,ratio!=1]


def catalog(train):
    pool,by_key=Counter(),defaultdict(Counter)
    alphabet={""}
    for (key,start,end),n in train.items():
        by_key[key][start,end]=n
        pool[start,end]+=n
        alphabet.update((start,end))
    denominator=pool.total()+len(alphabet)**2
    rules={}
    for key,table in sorted(by_key.items()):
        first,last=Counter(),Counter()
        for (s,t),n in table.items():
            first[s]+=n
            last[t]+=n
        def best(c):
            return sorted(c,key=lambda k:(-c[k],k))[:2]
        if min(len(first),len(last))<2:
            continue
        a,b=sorted(best(first))
        x,y=sorted(best(last))
        cells=((a,x),(a,y),(b,x),(b,y))
        rules[key]=(cells,pairing.global_odds(train,pool,denominator,key,cells))
    return rules


def build_group(pages, rules, audit, budget):
    ledger=dict(supported=[],catalog_page_cells=0,mobile_page_cells=0,isolated_mobile=0)
    by_key=defaultdict(list)
    for name,table in sorted(pages.items()):
        for key,(cells,odds) in sorted(rules.items()):
            counts=tuple(table[key,s,e] for s,e in cells)
            if not sum(counts):
                continue
            ledger["catalog_page_cells"]+=1
            law=laws(counts,odds,audit)
            if law:
                ledger["mobile_page_cells"]+=1
                by_key[key].append((name,counts,law))
        budget()
    for key,rows in sorted(by_key.items()):
        if len(rows)<2:
            ledger["isolated_mobile"]+=1
            continue
        result=score([r[2] for r in rows],audit)
        ledger["supported"].append([key,[[r[0],r[1]] for r in rows],result])
        budget()
    assert ledger["mobile_page_cells"]==ledger["isolated_mobile"]+sum(len(r[1]) for r in ledger["supported"])
    return ledger


def assess(ledger,audit,seed):
    groups={g:r["supported"] for g,r in ledger.items() if r["supported"]}
    cells=sum(map(len,groups.values()))
    pages=sum(len(r[1]) for z in groups.values() for r in z)
    responsive={g:sum(row[2][-1] for row in rs) for g,rs in groups.items()}
    count=sum(responsive.values())
    nresponsive=sum(n>0 for n in responsive.values())
    passes=cells>=45 and len(groups)>=15 and pages>=90 and count>=30 and nresponsive>=12
    panel=dict(status="UNASSESSABLE",support=dict(groups=len(groups),cells=cells,pages=pages,
             changed_cells=count,changed_groups=nresponsive,passes=passes),
             ledger_totals={k:sum(r[k] for r in ledger.values())
                            for k in ("catalog_page_cells","mobile_page_cells","isolated_mobile")})
    if passes:
        samples={}
        observed={}
        shared_expected={}
        for g,rs in groups.items():
            npages=sum(len(r[1]) for r in rs)
            npairs=sum(r[2][3] for r in rs)
            point=F(sum(r[2][0] for r in rs),SCALE*npages)
            samples[g]=[point-NUMERIC_GUARD,point+NUMERIC_GUARD]
            point=F(sum(r[2][1] for r in rs),SCALE*npairs)
            observed[g]=[point-NUMERIC_GUARD,point+NUMERIC_GUARD]
            shared_expected[g]=F(sum(r[2][2] for r in rs),SCALE*npairs)
        effect=inventory.roles.statistic(samples,seed,audit,F(1,100))
        covariance=inventory.roles.statistic(observed,seed+1,audit,F(1,1000))
        panel.update(effect=effect,status=inventory.replacement.decision(effect),
                     covariance=covariance,expected_shared_covariance=float(sum(shared_expected.values())/len(groups)))
    return panel


def verdict(panels):
    states=[p["status"] for p in panels]
    if all(s=="POSITIVE" for s in states):
        return "SHARED_ASSOCIATION"
    if all(s=="NEGATIVE" for s in states):
        return "SEPARATE_ADVANTAGE"
    if all(s=="EQUIVALENT" for s in states):
        return "EQUIVALENT"
    return "UNASSESSABLE" if "UNASSESSABLE" in states else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        for row in entries[v].values():
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
        forms=({w:tuple(w) for w in canonical},canonical)
        widths={w:(len(w),len(u)) for w,u in canonical.items()}
        nwords=sum(len(row["tokens"]) for row in entries[v].values())
        if not owned:
            assert (len(entries[v]),nwords)==((682,5682),(1575,14251))[vi]
        panels={}
        blocks={}
        for axis,m in enumerate(MAPS):
            groups=defaultdict(lambda:defaultdict(Counter))
            for row in entries[v].values():
                page_tally=groups[row["group"]][row["page"]]
                words=row["tokens"]
                for j,w in enumerate(words):
                    if min(widths[w])>=2:
                        form=forms[axis][w]
                        key=(pairing.role(j,len(words)),*widths[w])
                        page_tally[key,form[0],form[-1]]+=1
            if audit:
                all_counts=Counter()
                for book in groups.values():
                    for p in book.values():
                        all_counts.update(p)
            binding={}
            ledger={}
            for fold in sorted({folds[g] for g in groups}):
                fit=[g for g in sorted(groups) if folds[g]!=fold]
                held=[g for g in sorted(groups) if folds[g]==fold]
                training=Counter()
                for g in held if audit else fit:
                    for p in groups[g].values():
                        training.update(p)
                if audit:
                    off_fold=all_counts-training
                    assert off_fold.total()+training.total()==all_counts.total()
                    training=off_fold
                rules=catalog(training)
                binding[str(fold)]=dict(fit=fit,held=held,
                    fit_sha=sha256(encode(sorted(training.items()))).hexdigest(),
                    rule_sha=sha256(encode([[k,p,str(o)] for k,(p,o) in rules.items()])).hexdigest(),
                    rules=len(rules))
                for g in held:
                    ledger[g]=build_group(groups[g],rules,audit,budget)
                    checkpoint(dict(stage="GROUP_COMPLETE",view=v,map=m,fold=fold,group=g,
                                    scored=len(ledger[g]["supported"])))
            panels[m]=assess(ledger,audit,2062000+100*vi+10*axis)
            blocks[m]=dict(ledger=ledger,binding=binding)
        views[v]=dict(panels=panels,blocks=blocks,strict_lines=len(entries[v]),strict_words=nwords)
    return dict(outcome=verdict([p for z in views.values() for p in z["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    assert laws((5,0,1,0),F(2),False) is None
    for counts in ((4,2,5,3),(0,4,5,0),(7,0,0,3),(19,2,24,4)):
        for odds in (F(1),F(3,2),F(35,8)):
            result=laws(counts,odds,False)
            assert result==laws(counts,odds,True)
            assert result[0]==[pairing.donor_likelihood(counts,s*odds,True) for s in SHIFTS]
            a,b,c,d=counts
            flipped=laws((b,a,d,c),1/odds,False)
            assert result[0]==flipped[0][::-1]
            assert result[1]==[1-p for p in flipped[1][::-1]]
            assert score([result],False)==[0,0,0,0,False]
    a=laws((5,0,0,5),F(1),False)
    b=laws((0,5,5,0),F(1),False)
    assert score([a,a],False)==score([a,a],True)
    assert score([a,a],False)[0]>0>score([a,b],False)[0]
    assert assess({},False,2062000)["status"]=="UNASSESSABLE"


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
            for r,split,folds in invented.fixture():
                tokens,units,spans=(r[k].copy() for k in ("tokens","units","spans"))
                folio,line=r["locus_id"].rsplit(".",1)
                n=8 if r["source"]=="ZL" else 18
                first_half=sorted(map(str,range(1,n+1)))[:n//2]
                reversed_end=int(folio[1:-1])%3==0
                word="xac" if line in first_half else "yad"
                if reversed_end:
                    word={"xac":"xad","yad":"yac"}[word]
                for i in range(len(tokens)):
                    tokens[i]=word
                    units[i]=["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in word]
                    spans[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units[i])]
                f.write(encode(r | dict(tokens=tokens,units=units,spans=spans)))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["outcome"]=="SHARED_ASSOCIATION"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact direct and recurrence laws, reflected margins, single-page equality",
                "normal-path shared advantage, concordant and crossed group updates",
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
