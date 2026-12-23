"""Forecast a held endpoint pairing using companion association at fixed margins."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import comb, fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2034 as inventory, E2053 as packing, E2037 as invented

base, page, encode = inventory.base, inventory.page, inventory.encode
bridge, markers = inventory.bridge, inventory.markers
SOURCE, VIEWS, MAPS = inventory.SOURCE, inventory.VIEWS, inventory.MAPS
OUT = "results/E2061"
REG = "data/metadata/E2061_registration.json"
PROTOCOL = "experiments/E2061_COMPANION_ENDPOINT_PAIRING_PROTOCOL.md"
CODE = "tools/E2061.py"
HARD_SECONDS = 240
ALPHA = 16
ESTIMATORS = ("GLOBAL", "UNUPDATED", "COMPANION")
CONTRASTS = (("COMPANION_UNUPDATED",2,1),("COMPANION_GLOBAL",2,0),("GLOBAL_COIN",0,3))
GRID = 10**30
SHIFTS = (F(1,4), F(1), F(4))
MIXTURE = (F(1,4), F(1,2), F(1,4))


def role(i, n):
    return 0 if i == 0 else 2 if i == n-1 else 1


def tally(pages, units):
    return [Counter((key, form[w][0], form[w][-1])
                    for cell in pages for key, values in cell.items() for _, _, w in values)
            for form in units]


def global_odds(tallies, pool, denominator, key, cells):
    a,b,c,d = (tallies[key,s,e] + ALPHA * F(pool[s,e]+1, denominator) for s,e in cells)
    return a*d/(b*c)


def donor_likelihood(counts, odds, audit):
    a,b,c,d = counts
    row, other, column = a+b, c+d, a+c
    lo,hi = max(0,column-other), min(row,column)
    assert lo <= a <= hi
    if lo == hi:
        return F(1)
    num,den = odds.numerator,odds.denominator
    if audit:
        def term(i):
            return comb(row,i)*comb(other,column-i)*num**(i-lo)*den**(hi-i)
        return F(term(a), sum(term(i) for i in range(lo,hi+1)))
    weights=[comb(row,lo)*comb(other,column-lo)*den**(hi-lo)]
    for i in range(lo,hi):
        advance=weights[-1]*(row-i)*(column-i)*num
        step=(i+1)*(other-column+i+1)*den
        following,remainder=divmod(advance,step)
        assert remainder==0 and following>0
        weights.append(following)
    return F(weights[a-lo],sum(weights))


def forecasts(odds, counts, direct, audit):
    probabilities=[x/(1+x) for x in (o*odds for o in SHIFTS)]
    unupdated=sum(w*p for w,p in zip(MIXTURE,probabilities,strict=True))
    posterior=[w*donor_likelihood(counts,shift*odds,audit)
               for shift,w in zip(SHIFTS,MIXTURE,strict=True)]
    updated=sum(w*p for w,p in zip(posterior,probabilities,strict=True))/sum(posterior)
    correct=[odds/(1+odds),unupdated,updated,F(1,2)]
    if not direct:
        correct=[1-p for p in correct]
    return [round(GRID*p) for p in correct]


def donor_updates(odds, cells, counts, direct, cache, audit):
    if cells not in cache:
        abcd=tuple(counts[p] for p in cells)
        a,b,c,d=abcd
        mobile=max(0,a-d)<min(a+b,a+c)
        cache[cells]=[forecasts(odds,abcd,True,audit),mobile]
    direct_probs,mobile=cache[cells]
    return (direct_probs if direct else [GRID-p for p in direct_probs]),mobile


def assess(ledger, axis, audit, seed):
    rows={g:[q[2][axis] for q in row["queries"]] for g,row in ledger.items() if row["queries"]}
    support=dict(queries=sum(map(len,rows.values())),groups=len(rows))
    contrasts={}
    for i,(name,left,right) in enumerate(CONTRASTS):
        responsive={g:sum(p[left]!=p[right] for p,mobile in z
                          if mobile or right==3) for g,z in rows.items()}
        sizes=support | dict(responsive=sum(responsive.values()),
                             responsive_groups=sum(n>0 for n in responsive.values()))
        passes=(sizes["queries"]>=100 and sizes["groups"]>=15 and
                sizes["responsive"]>=40 and sizes["responsive_groups"]>=12)
        test=contrasts[name]=dict(status="UNASSESSABLE",support=sizes|dict(passes=passes))
        if passes:
            groups={g:packing.pack(F(fsum(log2(p[left]/p[right]) for p,_ in z)/len(z)))
                    for g,z in rows.items()}
            effect=inventory.roles.statistic(groups,seed+i,audit,F(1,100))
            test.update(effect=effect,status=inventory.replacement.decision(effect))
    means={name:fsum(fsum(log2(p[i]/GRID) for p,_ in zs)/len(zs)
                     for zs in rows.values())/len(rows)
           for i,name in enumerate((*ESTIMATORS,"COIN"))} if rows else {}
    mobile=sum(q[1] for z in rows.values() for q in z)
    return dict(contrasts=contrasts,mean_log_scores=means,donor_mobile=mobile,roster=support)


def verdict(panels):
    states=[p["contrasts"][k]["status"] for p in panels
            for k in ("COMPANION_UNUPDATED","COMPANION_GLOBAL")]
    if all(s=="POSITIVE" for s in states):
        return "COMPANION_ASSOCIATION"
    return "UNASSESSABLE" if "UNASSESSABLE" in states else "OPEN"


def collect(groups, units, folds, audit, budget, checkpoint, view):
    ledger,binding={},{}
    full=tally([p for book in groups.values() for p in book.values()],units) if audit else None
    for f in sorted({folds[g] for g in groups}):
        train=sorted(g for g in groups if folds[g]!=f)
        held=sorted(g for g in groups if folds[g]==f)
        if audit:
            local=tally([p for g in held for p in groups[g].values()],units)
            training=[a-b for a,b in zip(full,local,strict=True)]
            assert all(a.total()==b.total()+c.total() for a,b,c in zip(full,training,local,strict=True))
        else:
            training=tally([p for g in train for p in groups[g].values()],units)
        pools=[]
        for table in training:
            pool=Counter()
            vocabulary={""}
            for (_,start,end),n in table.items():
                pool[start,end]+=n
                vocabulary.update((start,end))
            pools.append((pool,pool.total()+len(vocabulary)**2))
        binding[str(f)]=dict(train=train,held=held,
                             fits_sha=sha256(encode([sorted(t.items()) for t in training])).hexdigest())
        for g in held:
            book=groups[g]
            entry=ledger[g]=dict(queries=[],pages=len(book),geometric_pairs=0,no_donors=0,
                                 repeated_endpoint=0,within_line=0)
            if len(book)<2:
                continue
            all_donors=tally(list(book.values()),units) if audit else None
            for p,cells_on_page in sorted(book.items()):
                if audit:
                    own=tally([cells_on_page],units)
                    donors=[a-b for a,b in zip(all_donors,own,strict=True)]
                else:
                    donors=tally([c for q,c in book.items() if q!=p],units)
                by_stratum=[defaultdict(Counter),defaultdict(Counter)]
                for target,donor in zip(by_stratum,donors,strict=True):
                    for (k,s,e),n in donor.items():
                        target[k][s,e]=n
                for key,slots in sorted(cells_on_page.items()):
                    caches=[{},{}]
                    count=len(slots)//2
                    for u,v in zip(slots[:count],slots[-count:] if count else (),strict=True):
                        entry["geometric_pairs"]+=1
                        if u[0]==v[0]:
                            entry["within_line"]+=1
                            continue
                        if not by_stratum[0][key]:
                            entry["no_donors"]+=1
                            continue
                        endpoints=[]
                        for form in units:
                            a,b=form[u[2]],form[v[2]]
                            endpoints.append((a[0],b[0],a[-1],b[-1]))
                        if any(a==b or x==y for a,b,x,y in endpoints):
                            entry["repeated_endpoint"]+=1
                            continue
                        predictions=[]
                        for axis,(a,b,x,y) in enumerate(endpoints):
                            s,t=sorted((a,b))
                            e,z=sorted((x,y))
                            cells=((s,e),(s,z),(t,e),(t,z))
                            odds=global_odds(training[axis],*pools[axis],key,cells)
                            predictions.append(donor_updates(odds,cells,by_stratum[axis][key],
                                                             (a==s)==(x==e),caches[axis],audit))
                        ident=sha256(encode((p,key,u[:2],v[:2]))).hexdigest()
                        entry["queries"].append([ident,key,predictions])
                    budget()
            assert entry["geometric_pairs"]==sum(entry[k] for k in
                ("within_line","no_donors","repeated_endpoint"))+len(entry["queries"])
            checkpoint(dict(stage="GROUP_COMPLETE",view=view,fold=f,group=g,scored=len(entry["queries"])))
    return ledger,binding


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        for row in entries[v].values():
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
        units=({w:tuple(w) for w in canonical},canonical)
        widths={w:(len(w),len(u)) for w,u in canonical.items()}
        nwords=sum(len(row["tokens"]) for row in entries[v].values())
        if not owned:
            assert (len(entries[v]),nwords)==((682,5682),(1575,14251))[vi]
        groups=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
        for locus,row in sorted(entries[v].items()):
            cells=groups[row["group"]][row["page"]]
            words=row["tokens"]
            for j,w in enumerate(words):
                if min(widths[w])>=2:
                    cells[(role(j,len(words)),*widths[w])].append((locus,j,w))
        ledger,binding=collect(groups,units,folds,audit,budget,checkpoint,v)
        panels={m:assess(ledger,i,audit,2061000+100*vi+10*i) for i,m in enumerate(MAPS)}
        views[v]=dict(panels=panels,ledger=ledger,fits=binding,strict_lines=len(entries[v]),strict_words=nwords)
    return dict(outcome=verdict([p for z in views.values() for p in z["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    assert donor_likelihood((4,2,5,3),F(1),False)==F(comb(6,4)*comb(8,5),comb(14,9))
    for odds in (F(1,4),F(1),F(3,2),F(4),F(20001,415)):
        for cells in ((4,2,5,3),(0,0,1,0),(0,4,5,0),(7,0,0,3),(119,2,125,4)):
            assert donor_likelihood(cells,odds,False)==donor_likelihood(cells,odds,True)
            a,b,c,d=cells
            assert donor_likelihood(cells,odds,False)==donor_likelihood((b,a,d,c),1/odds,True)
            p,q=forecasts(odds,cells,True,False),forecasts(odds,cells,False,True)
            assert all(x+y==GRID for x,y in zip(p,q,strict=True))
    empty=forecasts(F(3,2),(1,0,1,0),True,False)
    assert empty[1]==empty[2]
    assert forecasts(F(1),(7,0,0,3),True,False)[2]>GRID//2
    assert forecasts(F(1),(0,7,3,0),True,False)[2]<GRID//2
    assert assess({},0,False,2061000)["contrasts"]["COMPANION_UNUPDATED"]["status"]=="UNASSESSABLE"
    cells=(("a","c"),("a","e"),("b","c"),("b","e"))
    cache={}
    at=donor_updates(F(1),cells,Counter({cells[0]:7,cells[3]:4}),True,cache,False)
    opp=donor_updates(F(1),cells,Counter({cells[0]:7,cells[3]:4}),False,{},True)
    assert at[1] and opp[1] and all(x+y==GRID for x,y in zip(at[0],opp[0],strict=True))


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
        assert all(x["roster"]["queries"]>=100 and x["donor_mobile"]>=40
                   for v in result["views"].values() for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["literal central hypergeometric, independent recurrence, reverse complement",
                "fixed margins, immobile donor neutrality, concordant and crossed donor updates",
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
