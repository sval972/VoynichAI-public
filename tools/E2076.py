"""Bound mirrored edge-family advantages over alternative matched spellings."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2070 as paired

base,page,encode=paired.base,paired.page,paired.encode
markers,inventory,invented=paired.markers,paired.inventory,paired.invented
SOURCE,VIEWS,MAPS=paired.SOURCE,paired.VIEWS,paired.MAPS
OUT="results/E2076"
REG="data/metadata/E2076_registration.json"
PROTOCOL="experiments/E2076_MIXED_READING_EDGE_PROTOCOL.md"
CODE="tools/E2076.py"
HARD_SECONDS=240
LIMIT=18
MARGIN=F(2,100)


def gap(keys):
    return sum(1 if axis==0 else -1 for axis,_ in keys)


def exact_endpoints(options, audit,budget):
    if audit:
        values=[]
        for i,picks in enumerate(product(*options)):
            if i%1024==0:
                budget()
            values.append(gap(set().union(*picks)))
        return min(values),max(values)
    states={frozenset()}
    for options_at_site in options:
        updated=set()
        for j,chosen in enumerate(states):
            if j%1024==0:
                budget()
            for u in options_at_site:
                updated.add(chosen|u)
        states=updated
    values=list(map(gap,states))
    return min(values),max(values)


def connected(possible,audit):
    if audit:
        neighbors=[set() for _ in possible]
        for i,j in combinations(range(len(possible)),2):
            if possible[i]&possible[j]:
                neighbors[i].add(j)
                neighbors[j].add(i)
        unseen=set(range(len(possible)))
        components=[]
        while unseen:
            todo=[min(unseen)]
            members=set()
            while todo:
                i=todo.pop()
                if i in unseen:
                    unseen.remove(i)
                    members.add(i)
                    todo.extend(neighbors[i]&unseen)
            components.append(sorted(members))
        return components
    parent=list(range(len(possible)))
    def root(k):
        while parent[k]!=k:
            parent[k]=parent[parent[k]]
            k=parent[k]
        return k
    owner={}
    for i,choices in enumerate(possible):
        for q in choices:
            a,b=sorted((root(owner.setdefault(q,i)),root(i)))
            parent[b]=a
    blocks=defaultdict(list)
    for i in range(len(possible)):
        blocks[root(i)].append(i)
    return sorted(blocks.values())


def mixed(options,audit,budget):
    stable=frozenset().union(*(a&b for a,b in options))
    reduced=[(a-stable,b-stable) for a,b in options]
    assert all(not a or a!=b for a,b in reduced)
    reduced=[(a,b) for a,b in reduced if a or b]
    possible=[a|b for a,b in reduced]
    components=connected(possible,audit)
    results=[]
    low=high=gap(stable)
    for ids in components:
        keys=frozenset().union(*(possible[i] for i in ids))
        if len(ids)>LIMIT:
            nend=sum(k[0]==0 for k in keys)
            a,b=nend-len(keys),nend
        else:
            a,b=exact_endpoints([reduced[j] for j in ids],audit,budget)
        low+=a
        high+=b
        results.append([len(ids),len(keys),a,b])
    pure=[gap(set().union(*(q[j] for q in options))) for j in (0,1)]
    assert low<=min(pure)<=max(pure)<=high
    assert sum(r[0] for r in results)==len(reduced)
    assert len(set().union(*possible))==sum(r[1] for r in results)
    return dict(mixed=[low,high],pure=pure,base=gap(stable),components=results,
                exact=all(r[0]<=LIMIT for r in results))


def markers_of(w):
    return w.startswith("q"),w.endswith("y")


def family_keys(form,shape):
    return frozenset(((0,(shape,form[:-2])),(1,(shape,form[2:]))))


def page_row(linked,order,audit,budget):
    slots=[]
    census=Counter()
    for left,right in (linked[l] for l in order[0]):
        for i,(u,v) in enumerate(zip(left["tokens"],right["tokens"],strict=True)):
            a,b=tuple(left["units"][i]),tuple(right["units"][i])
            census["original_slots"]+=1
            census["original_typed_disagreements"]+=int(u!=v)
            s=(len(u),len(a),*markers_of(u))
            t=(len(v),len(b),*markers_of(v))
            assert s[:2]==t[:2]
            if s!=t:
                census["marker_exclusions"]+=1
                continue
            census["words"]+=1
            census["differing_slots"]+=int(u!=v or a!=b)
            slots.append((s,((tuple(u),tuple(v)),(a,b))))
    modes={}
    for j,m in enumerate(MAPS):
        options=[tuple(family_keys(q,s) for q in sides[j]) for s,sides in slots]
        result=modes[m]=mixed(options,audit,budget)
        result["candidates_sha256"]=sha256(encode([(s,sides[j]) for s,sides in slots])).hexdigest()
    measured=[v for v in modes.values()]
    floors=[z["mixed"][0] for z in measured]
    ceilings=[z["mixed"][1] for z in measured]
    pure=[n for z in measured for n in z["pure"]]
    ended=dict(modes=modes,lines=len(linked),
               roster_sha256=sha256(encode(order)).hexdigest(),census=dict(census),
               words=census["words"],differing_slots=census["differing_slots"],
               mixed_floor=min(floors),mixed_ceiling=max(ceilings),
               pure_floor=min(pure),pure_ceiling=max(pure),exact=all(z["exact"] for z in measured))
    assert ended["mixed_floor"]<=ended["pure_floor"]<=ended["pure_ceiling"]<=ended["mixed_ceiling"]
    return ended


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    x,y=(entries[v] for v in VIEWS)
    counts=Counter(only_zl=len(x.keys()-y.keys()),only_it=len(y.keys()-x.keys()))
    groups=defaultdict(lambda:defaultdict(dict))
    if audit:
        keys=[name for name in sorted(x.keys()|y.keys()) if name in x and name in y]
    else:
        keys=sorted(x.keys()&y.keys())
    for loc in keys:
        left,right=x[loc],y[loc]
        assert (left["group"],left["page"])==(right["group"],right["page"])
        counts["shared_lines"]+=1
        status=paired.compare_shape(left,right)
        counts["lines_"+status]+=1
        if status=="MATCHED":
            groups[left["group"]][left["page"]][loc]=(left,right)
        budget()
    ledger={}
    for g,book in sorted(groups.items()):
        ledger[g]={}
        for p,linked in sorted(book.items()):
            n=len(linked)
            order=[sorted(linked,key=lambda l:paired.original_rank(linked[l][axis])) for axis in (0,1)]
            assert all(len({paired.original_rank(pair[i]) for pair in linked.values()})==n for i in (0,1))
            if n<3:
                counts["short_pages"]+=1
                counts["short_page_lines"]+=n
                continue
            if order[0]!=order[1]:
                counts["order_disagreement_pages"]+=1
                counts["order_disagreement_lines"]+=n
                continue
            result=ledger[g][p]=page_row(linked,order,audit,budget)
            counts["pages"]+=1
            counts["lines"]+=n
            counts.update(result["census"])
        checkpoint(dict(stage="GROUP_COMPLETE",group=g,pages=len(ledger[g])))
    assert counts["lines_MATCHED"]==counts["lines"]+counts["short_page_lines"]+counts["order_disagreement_lines"]
    assert counts["original_slots"]==counts["words"]+counts["marker_exclusions"]
    if not owned:
        assert tuple(counts[k] for k in ("shared_lines","pages","lines","original_slots",
               "original_typed_disagreements"))==(679,57,493,4089,111)
    panels={k:measure(ledger,i==1,audit,2076000+100*i) for i,k in enumerate(("ALL","DISAGREEING_PAGES"))}
    return dict(outcome=verdict(panels["ALL"]),panels=panels,ledger=ledger,
                coverage=dict(counts),source_policy_counts=policy,protected_access=False)


def measure(books,discordant,audit,seed):
    subset={g:[p for p in pages.values() if p["words"] and (not discordant or p["differing_slots"])]
            for g,pages in books.items()}
    chosen={g:rows for g,rows in subset.items() if rows}
    pages=[r for rows in chosen.values() for r in rows]
    slots=sum(r["words"] for r in pages)
    disagreements=sum(r["differing_slots"] for r in pages)
    support=dict(groups=len(chosen),pages=len(pages),positions=slots,differing_slots=disagreements,
                 exact_pages=sum(r["exact"] for r in pages),
                 sign_counterexample_pages=sum(r["exact"] and r["mixed_floor"]<0<r["pure_floor"] for r in pages))
    passes=(slots>=600 and len(chosen)>=8 and len(pages)>=12 and disagreements>=40
            if discordant else slots>=1000 and len(chosen)>=15)
    names=("mixed_floor","mixed_ceiling","pure_floor","pure_ceiling")
    total={k:sum(r[k] for r in pages) for k in names}
    tests={}
    if passes:
        for k in names:
            values={}
            for g,rows in chosen.items():
                q=F(sum(r[k] for r in rows),sum(r["words"] for r in rows))
                values[g]=[q,q]
            e=inventory.roles.statistic(values,seed,audit,MARGIN)
            tests[k]=dict(status=inventory.replacement.decision(e),effect=e)
    return dict(tests=tests,support=support|dict(passes=passes),totals=total)


def verdict(panel):
    if not panel["support"]["passes"]:
        return "UNASSESSABLE"
    a=panel["tests"]["mixed_floor"]["status"]
    b=panel["tests"]["mixed_ceiling"]["status"]
    if a=="POSITIVE":
        return "BEGINNING_FLOOR"
    if b=="NEGATIVE":
        return "ENDING_CEILING"
    if a==b=="EQUIVALENT":
        return "MIXED_EQUIVALENT"
    return "OPEN"


def qualify():
    s=(3,3,False,False)
    def forms(pairs):
        return [tuple(family_keys(tuple(w),s) for w in pair) for pair in pairs]
    candidates=(("abc","ecd"),("abd","fbc"),("agd","agc"),("abc","abc"))
    for size in range(len(candidates)+1):
        sites=forms(candidates[:size])
        for v in (False,True):
            r=mixed(sites,v,lambda:None)
            assert r["exact"] and tuple(r["mixed"])==exact_endpoints(sites,not v,lambda:None)
    for v in (False,True):
        r=mixed(forms((("abc","dye"),("dxc","aze"))),v,lambda:None)
        assert r["pure"]==[1,1] and r["mixed"]==[-1,1]
        r=mixed(forms((("abc","abd"),)*(LIMIT+1)),v,lambda:None)
        assert not r["exact"] and r["mixed"][0]<=-1<=r["mixed"][1]
    assert family_keys(tuple("xy"),(2,2,False,True))==family_keys(tuple("zy"),(2,2,False,True))
    assert verdict(measure({},False,True,1))=="UNASSESSABLE"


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
                rank=int(line)
                if rank>3:
                    continue
                triplet=(("abc","add","xyg","xef","xeg","mnq","rst"),
                         ("abd","ddd","xyg","xef","xeg","mnq","rst"),
                         ("abc","add","xyg","xef","xeg","mnq","rst"))
                for i,word in enumerate(triplet[rank-1]):
                    if r["source"]=="IT" and word=="xyg":
                        word="xzg"
                    if r["source"]=="IT" and rank==3 and i==0 and folio=="f700r":
                        word="abcd"
                    tokens[i]=word
                    units[i]=["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in word]
                    spans[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units[i])]
                f.write(encode(r | dict(tokens=tokens,units=units,spans=spans,
                                        source_line_start=rank,source_line_end=rank)))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["panels"]["ALL"]["support"]["passes"]
        assert all(r["exact"] for pages in result["ledger"].values() for r in pages.values())
        assert result["coverage"]["lines_TYPED_WIDTH"]==1 and result["coverage"]["short_pages"]==1
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["same line counts and both widths checked before native graph scoring",
                "exact mixed extrema, interaction components and conservative large bounds",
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
