"""Bound fresh introductions for ordinary one-edit copying under page and line order."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations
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
OUT = "results/E2067"
REG = "data/metadata/E2067_registration.json"
PROTOCOL = "experiments/E2067_ORDERED_FRESH_STARTS_PROTOCOL.md"
CODE = "tools/E2067.py"
HARD_SECONDS = 240
GRAPH = markers.edits.model
ORDER = ("ANY_PAGE", "FIXED_LINES", "FIXED_WORDS")
STOCKS = ("LOCAL", "OTHER_GROUPS")
CONTRASTS = ((2,0),(1,0),(2,1))
NAMES = ("TOTAL_ORDER_COST","LINE_ORDER_COST","WITHIN_LINE_COST")
WORDS_BOUND = 19933
BOUND_BYTES = 8*1024**2
MARGIN = F(1,20)


def seed_roots(lines, edges, anchors, audit):
    n=len(lines)
    nodes=range(n)
    neighbor=[set() for _ in nodes]
    local=[]
    for a,b in edges:
        assert 0<=a<b<n
        neighbor[a].add(b)
        neighbor[b].add(a)
        if lines[a]==lines[b]:
            local.append((a,b))
    page_roots=[z[0] for z in GRAPH.components(nodes,edges,audit) if not anchors.intersection(z)]
    line_roots=[]
    for z in GRAPH.components(nodes,local,audit):
        if not anchors.intersection(z) and not any(lines[j]<lines[i] for i in z for j in neighbor[i]):
            line_roots.append(z[0])
    fixed=[i for i in nodes if i not in anchors and not any(j<i for j in neighbor[i])]
    modes=[sorted(page_roots),sorted(line_roots),fixed]
    assert list(map(len,modes))==sorted(map(len,modes))
    return modes


def page_roster(lines):
    origins={}
    offsets=[]
    for line,(offset,locus,words) in enumerate(sorted(lines)):
        offsets.append(offset)
        for i,w in enumerate(words):
            origins.setdefault(w,(line,i))
    assert len(offsets)==len(set(offsets))
    # Dict insertion order is the original sequence of first occurrences.
    names=list(origins)
    return names,[[sha256(encode(w)).hexdigest(),*origins[w]] for w in names]


def geometry(words, roster, side, g, seen_groups, audit):
    number={w:i for i,w in enumerate(words)}
    graph=sorted((i,number[v]) for i,w in enumerate(words) for v in side[w]
                 if v in number and i<number[v])
    anchors={i for i,w in enumerate(words) if any(o!=g for o in seen_groups[w])
             or any(any(o!=g for o in seen_groups[v]) for v in side[w])}
    ranks=[line for _,line,_ in roster]
    matrices=[seed_roots(ranks,graph,external,audit) for external in (set(),anchors)]
    assert all(len(x)>=len(y) for x,y in zip(*matrices,strict=True))
    return dict(edge_count=len(graph),edges_sha=sha256(encode(graph)).hexdigest(),
                outside_anchors=sorted(anchors),roots=matrices)


def summarise(ledger, units, audit, seed):
    values={s:defaultdict(list) for s in STOCKS}
    totals={s:Counter(types=0,any_page=0,fixed_lines=0,fixed_words=0) for s in STOCKS}
    for g,book in ledger.items():
        for row in book.values():
            n=len(row["roster"])
            m=row["maps"][units]
            for k,certificate in zip(STOCKS,m["roots"],strict=True):
                size=[len(x) for x in certificate]
                totals[k].update(types=n,any_page=size[0],fixed_lines=size[1],fixed_words=size[2])
                values[k][g].append((n,*size))
    result={}
    for q,k in enumerate(STOCKS):
        block=values[k]
        total=totals[k]
        n=total["types"]
        ratios={o:float(F(total[o.lower()],n)) for o in ORDER} if n else {}
        support=dict(types=n,groups=len(block),passes=n>=500 and len(block)>=20)
        panel=result[k]=dict(support=support,totals=dict(total),fractions=ratios,contrasts={})
        for i,(label,(a,b)) in enumerate(zip(NAMES,CONTRASTS,strict=True)):
            outcome=panel["contrasts"][label]=dict(status="UNASSESSABLE")
            if support["passes"]:
                points={}
                for g,rows in block.items():
                    assert all(r[1+b]<=r[1+a] for r in rows)
                    points[g]=packing.pack(F(sum(r[1+a]-r[1+b] for r in rows),sum(r[0] for r in rows)))
                effect=inventory.roles.statistic(points,seed+10*q+i,audit,MARGIN)
                outcome.update(status=inventory.replacement.decision(effect),effect=effect)
    return result


def verdict(panels):
    statuses=[p["LOCAL"]["contrasts"]["TOTAL_ORDER_COST"]["status"] for p in panels]
    if all(s=="POSITIVE" for s in statuses):
        return "LOCAL_ORDER_COST"
    if all(s=="EQUIVALENT" for s in statuses):
        return "LOCAL_ORDER_EQUIVALENT_AT_MARGIN"
    return "UNASSESSABLE" if "UNASSESSABLE" in statuses else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        seen_groups=defaultdict(set)
        pages=defaultdict(lambda:defaultdict(list))
        for loc,row in sorted(entries[v].items()):
            tokens=row["tokens"]
            bridge.remember(zip(tokens,row["units"],strict=True),canonical,inverse)
            g=row["group"]
            for w in set(tokens):
                seen_groups[w].add(g)
            pages[g][row["page"]].append((row["role"]["source_line_start"],loc,tokens))
        nwords=sum(len(r["tokens"]) for r in entries[v].values())
        if not owned:
            assert (len(entries[v]),nwords)==((682,5682),(1575,14251))[vi]
        units=({w:tuple(w) for w in canonical},canonical)
        side=[]
        binding=[]
        for m,form in zip(MAPS,units,strict=True):
            edges=GRAPH.edges(form,audit,budget)
            link={w:set() for w in form}
            for a,b in edges:
                assert form[a]!=form[b]
                link[a].add(b)
                link[b].add(a)
            side.append(link)
            binding.append([m,len(form),len(edges),sha256(encode(sorted(edges))).hexdigest()])
            checkpoint(dict(stage="GRAPH_COMPLETE",view=v,map=m,types=len(form),edges=len(edges)))
        ledger={}
        for g,book in sorted(pages.items()):
            rows=ledger[g]={}
            for p,recorded in sorted(book.items()):
                words,roster=page_roster(recorded)
                rows[p]=dict(roster=roster,maps={m:geometry(words,roster,neighbors,g,seen_groups,audit)
                                               for m,neighbors in zip(MAPS,side,strict=True)})
                budget()
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(rows)))
        panels={m:summarise(ledger,m,audit,2067000+100*vi+25*i) for i,m in enumerate(MAPS)}
        views[v]=dict(ledger=ledger,panels=panels,graphs=binding,
                      strict_lines=len(entries[v]),strict_words=nwords)
    entries_total=sum(len(row["roster"]) for v in views.values() for book in v["ledger"].values()
                      for row in book.values())
    if not owned:
        assert entries_total<=WORDS_BOUND
    return dict(outcome=verdict([r for v in views.values() for r in v["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    edges=[(0,2),(1,2),(3,4),(4,6),(5,6)]
    ranks=[0,0,0,1,2,2,3]
    target=[[0,3],[0,3,5],[0,1,3,5]]
    for mode in (False,True):
        assert seed_roots(ranks,edges,set(),mode)==target
    assert seed_roots(ranks,edges,{2,6},False)==[[],[3,5],[0,1,3,5]]
    assert seed_roots([0,1],[],{1},True)==[[0],[0],[0]]
    assert seed_roots([0,0],[(0,1)],{0},True)==[[],[],[]]
    worst=[65535]*WORDS_BOUND
    record=dict(roster=[["f"*64,65535,65535]]*WORDS_BOUND,
                maps={m:dict(edge_count=1_000_000,edges_sha="a"*64,outside_anchors=worst,
                             roots=[[worst]*3]*2) for m in MAPS})
    assert len(encode(record))<BOUND_BYTES*3//4
    vertices=tuple(range(4))
    edges=list(combinations(vertices,2))
    orders=list(permutations(vertices))
    location=[0,0,1,1]
    constrained=[o for o in orders if [location[i] for i in o]==location]
    for bitset in range(1<<len(edges)):
        graph={x for j,x in enumerate(edges) if bitset&(1<<j)}
        for supplied in range(1<<len(vertices)):
            anchors={i for i in vertices if supplied&(1<<i)}
            def walk(order):
                seen=set()
                fresh=0
                for i in order:
                    fresh+=i not in anchors and all(tuple(sorted((i,j))) not in graph for j in seen)
                    seen.add(i)
                return fresh
            expected=[min(map(walk,orders)),min(map(walk,constrained)),walk(vertices)]
            assert list(map(len,seed_roots(location,graph,anchors,False)))==expected
            assert list(map(len,seed_roots(location,graph,anchors,True)))==expected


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
        assert len(encode(result)) < BOUND_BYTES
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
                for i,word in enumerate(("abc","add","abd","xef","xyg","xeg","zwq")):
                    if rank%2==0:
                        word={"abc":"ddd","add":"add","abd":"ddd"}.get(word,word)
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
        assert result["outcome"]=="LOCAL_ORDER_COST"
        assert all(p["OTHER_GROUPS"]["fractions"]["FIXED_WORDS"]==0
                   for v in result["views"].values() for p in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["full-source upper encoding size at the fixed type budget",
                "known no-order, line-only, fixed-word costs and saturated anchor controls",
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
