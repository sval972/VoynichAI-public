"""Assess same-page presence of related spellings at fixed pooled group stock."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import comb, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2034 as previous, E2051 as geometry, E2053 as packing, E2037 as invented

base,page,encode=previous.base,previous.page,previous.encode
bridge,markers=previous.bridge,previous.markers
SOURCE,VIEWS,MAPS=previous.SOURCE,previous.VIEWS,previous.MAPS
OUT="results/E2058"
REG="data/metadata/E2058_registration.json"
PROTOCOL="experiments/E2058_PAGE_VOCABULARY_RELATIVES_PROTOCOL.md"
CODE="tools/E2058.py"
HARD_SECONDS=300
MODES=("REPLACE","INSERT")
NAMES=(*MODES,"REPLACE_MINUS_INSERT")
MARGIN=F(5)


def absent(n,hits,k,audit):
    assert 0<=hits<=n and 0<=k<=n
    if k>n-hits:
        return F()
    if audit:
        return prod((F(n-hits-i,n-i) for i in range(k)),start=F(1))
    return F(comb(n-hits,k),comb(n,k))


def linked(forms,audit,budget):
    if audit:
        shapes=defaultdict(list)
        for i,w in enumerate(forms):
            shapes[len(w)].append((i,w))
        result=[]
        for n,words in sorted(shapes.items()):
            for i,a in words:
                budget()
                for j,b in shapes.get(n+1,()):
                    if a[0]!=b[0] and a[-1]!=b[-1] and (len(a)>1 or a[0] not in b):
                        continue
                    ev=geometry.relation(a,b,True)
                    if ev:
                        result.append([i,j,ev-1])
        return sorted(result)
    exact={w:i for i,w in enumerate(forms)}
    assert len(exact)==len(forms)
    gaps=defaultdict(list)
    for i,a in enumerate(forms):
        if len(a)>=2:
            for j in range(len(a)):
                gaps[a[:j],a[j+1:]].append(i)
    edges=[]
    for j,b in enumerate(forms):
        budget()
        reductions={b[:i]+b[i+1:] for i in range(len(b))}
        insertions={exact[x] for x in reductions & exact.keys()}
        substitutions=set()
        for i in range(len(b)-1):
            substitutions.update(gaps.get((b[:i],b[i+2:]),()))
        edges.extend([i,j,1] for i in sorted(insertions))
        edges.extend([i,j,0] for i in sorted(substitutions-insertions))
    return sorted(edges)


def group_record(by_page,widths,units,audit,budget):
    pages=sorted(by_page)
    totals=Counter()
    totals_on_page={}
    observed={}
    by_word=defaultdict(Counter)
    seen_every=0
    for p,lines in by_page.items():
        here=Counter()
        actual=set()
        for w,r in lines:
            key=(r,*widths[w])
            here[key]+=1
            by_word[w][key]+=1
            actual.add(w)
        seen_every+=len(lines)
        totals.update(here)
        totals_on_page[p]=here
        observed[p]=actual
    vocabulary=sorted(by_word)
    ids=[]
    for w in vocabulary:
        counts=by_word[w]
        chance=[1-prod((absent(totals[k],n,totals_on_page[p][k],audit)
                         for k,n in sorted(counts.items())),start=F(1)) for p in pages]
        evidence=[int(w in observed[p]) for p in pages]
        assert all(x not in (0,1) or x==y for x,y in zip(chance,evidence,strict=True))
        ids.append([sha256(encode(w)).hexdigest(),list(map(str,chance)),evidence])
    graphs={m:linked([form[w] for w in vocabulary],audit,budget) for m,form in zip(MAPS,units,strict=True)}
    return dict(types=ids,pages=pages,tokens=seen_every,edges=graphs)


def group_scores(row,m):
    view=[([F(p) for p in z[1]],z[2]) for z in row["types"]]
    total,possible,forced,hits=[0,0],[0,0],[0,0],[0,0]
    expected=[F(),F()]
    for a,b,k in row["edges"][m]:
        for p,q,seen,other in zip(view[a][0],view[b][0],view[a][1],view[b][1],strict=True):
            probability=p*q
            actual=seen*other
            total[k]+=1
            if probability in (0,1):
                assert actual==probability
                forced[k]+=actual
            else:
                possible[k]+=1
                hits[k]+=actual
                expected[k]+=probability
    assert all(o<=n<=t and f+o<=t for o,n,t,f in zip(hits,possible,total,forced,strict=True))
    return total,possible,forced,hits,expected


def support(numbers,axis):
    active=[z for z in numbers.values() if z[1][axis]]
    possible=sum(z[1][axis] for z in active)
    hits=sum(z[3][axis] for z in active)
    breadth=sum(z[3][axis]>0 for z in active)
    passed=possible>=1000 and len(active)>=20 and hits>=100 and breadth>=15
    return dict(groups=len(active),possible=possible,events=hits,event_groups=breadth,passes=passed)


def assessment(ledger,m,audit,seed):
    data={g:group_scores(row,m) for g,row in ledger.items()}
    match={g:z for g,z in data.items() if all(z[1])}
    checks={name:support(data,k) for k,name in enumerate(MODES)}
    same_sample={name:support(match,k) for k,name in enumerate(MODES)}
    checks[NAMES[2]]=dict(passes=all(q["passes"] for q in same_sample.values()),matched=same_sample)
    measures={
        name:{g:1000*(z[3][k]-z[4][k])/z[1][k] for g,z in data.items() if z[1][k]}
        for k,name in enumerate(MODES)
    }
    measures[NAMES[2]]={g:measures[MODES[0]][g]-measures[MODES[1]][g] for g in match}
    outcomes={}
    for i,name in enumerate(NAMES):
        q=outcomes[name]=dict(status="UNASSESSABLE",support=checks[name])
        if checks[name]["passes"]:
            effect=previous.roles.statistic({g:packing.pack(d) for g,d in measures[name].items()},seed+i,audit,MARGIN)
            q.update(status=previous.replacement.decision(effect),effect=effect)
    n_groups=sum(len(z["pages"])>=2 for z in ledger.values())
    counts={name:{k:sum(r[i][j] for r in data.values()) for i,k in enumerate(("total","possible","forced","observed"))}
            for j,name in enumerate(MODES)}
    return dict(tests=outcomes,counts=counts,multiple_page_groups=n_groups,
                pages=sum(len(z["pages"]) for z in ledger.values()),
                tokens=sum(z["tokens"] for z in ledger.values()))


def verdict(panels):
    states=[p["tests"][k]["status"] for p in panels for k in (MODES[0],NAMES[2])]
    if all(x=="POSITIVE" for x in states):
        return "SELECTIVE_PAGE_CONCENTRATION"
    if any(x=="UNASSESSABLE" for x in states):
        return "UNASSESSABLE"
    return "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        places=defaultdict(lambda:defaultdict(list))
        for locus,row in sorted(entries[v].items()):
            words=row["tokens"]
            bridge.remember(zip(words,row["units"],strict=True),canonical,inverse)
            places[row["group"]][row["page"]].extend((w,0 if i==0 else 2 if i==len(words)-1 else 1)
                                                    for i,w in enumerate(words))
        words=sum(len(ws) for pg in places.values() for ws in pg.values())
        if not owned:
            assert (len(entries[v]),words)==((682,5682),(1575,14251))[vi]
        units=({w:tuple(w) for w in canonical},canonical)
        widths={w:(len(w),len(u)) for w,u in canonical.items()}
        result={}
        for g, book in sorted(places.items()):
            result[g]=group_record(book,widths,units,audit,budget)
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(book),tokens=result[g]["tokens"]))
        panels={m:assessment(result,m,audit,2058000+100*vi+10*i) for i,m in enumerate(MAPS)}
        views[v]=dict(ledger=result,panels=panels,strict_lines=len(entries[v]),strict_words=words)
    return dict(outcome=verdict([p for v in views.values() for p in v["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    from itertools import combinations
    for n in range(1,8):
        for hits in range(n+1):
            for k in range(n+1):
                choices=list(combinations(range(n),k))
                expected=F(sum(all(x>=hits for x in s) for s in choices),len(choices))
                assert all(absent(n,hits,k,mode)==expected for mode in (False,True))
    forms=[tuple(w) for w in ("a","bc","abc","abxc","axyc","bbbc","abb","bb")]
    observed=linked(forms,False,lambda:None)
    assert observed==linked(forms,True,lambda:None)
    assert [2,3,1] in observed and [2,4,0] in observed
    values={m:[[0,1,0],[0,2,1]] for m in MAPS}
    toy = dict(types=[["a",["1/2","1/2"],[1,0]],["b",["1/2","1/2"],[1,0]],["c",["1/2","1/2"],[0,1]]],
               pages=["one","two"],tokens=3,edges=values)
    result=group_scores(toy,MAPS[0])
    assert result==([2,2],[2,2],[0,0],[1,0],[F(1,2),F(1,2)])
    assert not support({str(g):result for g in range(10)},0)["passes"]
    records, links = [], []
    for k in range(2):
        for i in range(26):
            first=len(records)
            other=[1,0] if k==0 or i%2==0 else [0,1]
            records.extend([[str(first),["1/2","1/2"],[1,0]],[str(first+1),["1/2","1/2"],other]])
            links.append([first,first+1,k])
    pattern=dict(types=records,pages=["one","two"],tokens=len(records),edges={m:links for m in MAPS})
    notes={str(g):pattern for g in range(20)}
    for audit in (False,True):
        tests=assessment(notes,MAPS[0],audit,2058000)["tests"]
        assert tests["REPLACE"]["status"]=="POSITIVE"
        assert tests["INSERT"]["status"]=="EQUIVALENT"
        assert tests["REPLACE_MINUS_INSERT"]["status"]=="POSITIVE"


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
                for i,word in enumerate(("abc","axyc","abxc","rts")):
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
        assert all(x["counts"]["REPLACE"]["total"]>0 and x["multiple_page_groups"]>0
                   for v in result["views"].values() for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exhaustive finite-stock absence probabilities and the product of distinct width cells",
                "literal insertion and replacement shape adjudication, strict mobile and signed controls",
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
