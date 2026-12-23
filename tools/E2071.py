"""Compare exact fresh-start counts with the expectation under matched whole-line orders."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2034 as inventory, E2053 as packing, E2037 as invented, E2066 as ordering, E2067 as seeds

base, page, encode = inventory.base, inventory.page, inventory.encode
bridge, markers = inventory.bridge, inventory.markers
SOURCE, VIEWS, MAPS = inventory.SOURCE, inventory.VIEWS, inventory.MAPS
OUT = "results/E2071"
REG = "data/metadata/E2071_registration.json"
PROTOCOL = "experiments/E2071_MATCHED_LINE_ORDER_ROOTS_PROTOCOL.md"
CODE = "tools/E2071.py"
HARD_SECONDS = 240
NAMES = ("WORD_COUNT","JOINT_LINE_WIDTH","WORD_COUNT_ON_JOINT")
GRID = 10**12
MARGIN = F(1,50)


def slots(rows,widths):
    bands=[]
    exact=[]
    for i,(_,_,words) in enumerate(rows):
        edge=0 if i==0 else 2 if i==len(rows)-1 else 1
        base=(edge,len(words))
        total_typed=sum(widths[w][0] for w in words)
        total_units=sum(widths[w][1] for w in words)
        bands.append(base)
        exact.append((*base,total_typed,total_units))
    return bands,exact


def membership(w,neighbors,rows,in_line,positions,audit):
    if audit:
        chain=[]
        for table in in_line:
            own=table.get(w)
            related=[table[x] for x in table.keys()&neighbors]
            earliest=min(related,default=None)
            if own is not None and (earliest is None or own<earliest):
                chain.append(1)
            else:
                chain.append(2 if earliest is not None else 0)
        return tuple(chain)
    first_related={}
    for n in neighbors:
        for k,i in positions[n].items():
            first_related[k]=min(i,first_related.get(k,i))
    own=positions[w]
    masks=[0]*len(rows)
    for k in own.keys()|first_related.keys():
        masks[k]=1 if k in own and (k not in first_related or own[k]<first_related[k]) else 2
    return tuple(masks)


def pack(counts):
    return [counts[0],counts[1],round(counts[2]*GRID)]


def page_record(rows,widths,forms,audit,budget):
    rows=sorted(rows)
    assert len(rows)==len({z[0] for z in rows})
    stages=slots(rows,widths)
    words,roster=seeds.page_roster(rows)
    by_word={w:{} for w in words}
    positions=[]
    for k,(_,_,row) in enumerate(rows):
        table={}
        for j,w in enumerate(row):
            table.setdefault(w,j)
        positions.append(table)
        for w,j in table.items():
            by_word[w][k]=j
    maps={}
    for m,form in zip(MAPS,forms,strict=True):
        n=len(words)
        edges=seeds.GRAPH.edges({i:form[w] for i,w in enumerate(words)},audit,budget)
        neighbors={w:set() for w in words}
        for a,b in edges:
            u,v=words[a],words[b]
            neighbors[u].add(v)
            neighbors[v].add(u)
        groups=[[0,0,F(0)] for _ in NAMES]
        caches=[{},{}]
        facts=[]
        actual=0
        for i,w in enumerate(words):
            mask=membership(w,neighbors[w],rows,positions,by_word,audit)
            is_root=int(ordering.first_of(mask)==1)
            actual+=is_root
            probabilities=[]
            for cache,stage in zip(caches,stages,strict=True):
                if mask not in cache:
                    cache[mask]=ordering.law(mask,stage,audit)[0]
                probabilities.append(cache[mask])
            a,b=probabilities
            assert a not in (0,1) or a==is_root
            assert b not in (0,1) or b==is_root
            assert (not 0<b<1) or 0<a<1
            for k,prob,selected in ((0,a,0<a<1),(1,b,0<b<1),(2,a,0<b<1)):
                if selected:
                    count=groups[k]
                    count[0]+=1
                    count[1]+=is_root
                    count[2]+=prob
            facts.append((i,is_root,round(a*GRID),round(b*GRID)))
            if i%32==0:
                budget()
        target=seeds.seed_roots([x[1] for x in roster],edges,set(),audit)
        assert actual==len(target[-1])
        maps[m]=dict(types=n,actual=actual,shape_data=[pack(x) for x in groups],
                     proof=sha256(encode([roster,sorted(edges),facts])).hexdigest())
    return dict(maps=maps,lines=len(rows),words=sum(len(z[2]) for z in rows),
                mobility=[sum(m>1 for m in Counter(z).values()) for z in stages],
                layout_sha=sha256(encode([list(stages[0]),list(stages[1])])).hexdigest())


def assess(ledger,m,audit,seed):
    tests={}
    for j,label in enumerate(NAMES):
        groups={}
        for g,rows in ledger.items():
            values=[p["maps"][m]["shape_data"][j] for p in rows.values()]
            v=[sum(x[i] for x in values) for i in range(3)]
            if v[0]:
                groups[g]=v
        n=sum(v[0] for v in groups.values())
        actual=sum(v[1] for v in groups.values())
        expected=sum(v[2] for v in groups.values())
        ok=n>=250 and len(groups)>=15
        panel=tests[label]=dict(status="UNASSESSABLE",support=dict(events=n,groups=len(groups),passes=ok),
                               observed=actual,expected=expected/GRID)
        if ok:
            values={}
            for g,(n,ob,ex) in groups.items():
                point=F(ex-GRID*ob,n*GRID)
                guard=F(1,2*GRID)
                values[g]=[point-guard,point+guard]
            effect=inventory.roles.statistic(values,seed+j,audit,MARGIN)
            panel.update(status=inventory.replacement.decision(effect),effect=effect)
    total=dict(types=sum(row["maps"][m]["types"] for b in ledger.values() for row in b.values()),
               observed=sum(row["maps"][m]["actual"] for b in ledger.values() for row in b.values()))
    return dict(tests=tests,totals=total)


def verdict(panels):
    states=[p["tests"]["WORD_COUNT"]["status"] for p in panels]
    if all(x=="POSITIVE" for x in states):
        return "RECORDED_ORDER_FEWER_ROOTS"
    if all(x=="NEGATIVE" for x in states):
        return "RECORDED_ORDER_MORE_ROOTS"
    if all(x=="EQUIVALENT" for x in states):
        return "ORDER_EFFECT_EQUIVALENT"
    return "UNASSESSABLE" if "UNASSESSABLE" in states else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        groups=defaultdict(lambda:defaultdict(list))
        nwords=0
        for loc,row in sorted(entries[v].items()):
            words=row["tokens"]
            bridge.remember(zip(words,row["units"],strict=True),canonical,inverse)
            nwords+=len(words)
            groups[row["group"]][row["page"]].append((row["role"]["source_line_start"],loc,words))
        if not owned:
            assert (len(entries[v]),nwords)==((682,5682),(1575,14251))[vi]
        forms=({w:tuple(w) for w in canonical},canonical)
        widths={w:(len(w),len(u)) for w,u in canonical.items()}
        ledger={}
        for g,book in sorted(groups.items()):
            records={p:page_record(rows,widths,forms,audit,budget) for p,rows in sorted(book.items())}
            ledger[g]=records
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(records)))
        assert sum(z["words"] for rows in ledger.values() for z in rows.values())==nwords
        panels={m:assess(ledger,m,audit,2071000+100*vi+10*i) for i,m in enumerate(MAPS)}
        views[v]=dict(panels=panels,ledger=ledger,strict_lines=len(entries[v]),strict_words=nwords)
    return dict(outcome=verdict([p for z in views.values() for p in z["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    lines=[(i,f"page.{i}",words) for i,words in enumerate((["abc"],["abd"],["add"],["abc"]),1)]
    words={w for _,_,s in lines for w in s}
    shapes={w:tuple(w) for w in words}
    widths={w:(len(w),len(w)) for w in words}
    direct=page_record(lines,widths,(shapes,shapes),False,lambda:None)
    assert direct==page_record(lines,widths,(shapes,shapes),True,lambda:None)
    for m in MAPS:
        state=direct["maps"][m]
        assert state["actual"]==1 and state["types"]==3
        assert state["shape_data"]==[[1,0,GRID//2]]*3
    for mask,block in (((1,0,2,1),(0,1,1,2)),((0,2,1,0,2,1),(0,1,1,2,2,3))):
        law=ordering.enumerate_reference(mask,block)
        assert ordering.law(mask,block,False)==law==ordering.law(mask,block,True)
    a=assess({},MAPS[0],False,2071000)
    assert a["tests"]["WORD_COUNT"]["status"]=="UNASSESSABLE"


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
                _,line=r["locus_id"].rsplit(".",1)
                rank=int(line)
                if rank>4:
                    continue
                row=("abc","efg","klm","opq","rst","vwy","zuz")
                bridge_row=("abd","efh","kln","opr","rsu","vwx","zuy")
                leaf_row=("ajd","eih","kzn","oxr","rdu","vtx","zpy")
                for i,word in enumerate((row,bridge_row,leaf_row,row)[rank-1]):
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
        assert result["outcome"]=="RECORDED_ORDER_FEWER_ROOTS"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["fixed outer lines, exact whole-line strata and tiny explicit enumeration",
                "before-first-type membership and independent first roots with known favorable order",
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
