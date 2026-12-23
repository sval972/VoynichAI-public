"""Compare the actual fragment cuts with exact same-width alternatives."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, permutations, product
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2111 as intact

base,page,encode,markers = intact.base,intact.page,intact.encode,intact.markers
SOURCE,VIEWS,HARD_SECONDS = intact.SOURCE,intact.VIEWS,intact.HARD_SECONDS
OUT = "results/E2187"
REG = "data/metadata/E2187_registration.json"
PROTOCOL = "experiments/E2187_MATCHED_CHUNK_WIDTH_ORDER_PROTOCOL.md"
CODE = "tools/E2187.py"
PANELS = {"UNFAMILIAR":(100,15),"FULL":(150,15),"FAMILIAR":(75,12)}
DISPOSITIONS = ("short","too_few_chunks","fixed_widths","layout_cap","work_cap",
                "documented_singleton","no_distinct_match","paired")
MAX_LAYOUTS, MAX_PER_BAG, MAX_TOTAL = 24,4096,16384
MARGIN = Fraction(2,100)


def chunks(middle, widths, audit):
    if audit:
        end = tuple(accumulate(widths, initial=0))
        return tuple(middle[a:b] for a,b in zip(end,end[1:]))
    out = []
    p = 0
    for count in widths:
        out.append(middle[p:p+count])
        p += count
    assert p == len(middle)
    return tuple(out)


def surfaces(prefix, bag, suffix, stock, familiar, audit):
    result = set()
    for order in intact.inventory.multiset_orders(bag,audit):
        completed = prefix+intact.flatten(order)+suffix
        if (completed in stock)==familiar:
            result.add(completed)
    return tuple(sorted(result))


def pair_class(word, prefix, body, suffix, stock, audit, budget):
    widths = tuple(map(len,body))
    size = intact.inventory.permutations_count(tuple(sorted(widths)))
    if size == 1:
        return "fixed_widths",None
    if size > MAX_LAYOUTS:
        return "layout_cap",None
    middle = intact.flatten(body)
    layouts = intact.inventory.multiset_orders(tuple(sorted(widths)),audit)
    bags = {layout:tuple(sorted(chunks(middle,layout,audit))) for layout in layouts}
    assert len(bags)==size
    assert bags[widths]==tuple(sorted(body))
    costs = [intact.inventory.permutations_count(b) for b in bags.values()]
    if max(costs)>MAX_PER_BAG or sum(costs)>MAX_TOTAL:
        return "work_cap",None
    known = word in stock
    doc = bags[widths]
    selected = surfaces(prefix,doc,suffix,stock,known,audit)
    assert word in selected
    n = len(selected)
    if n == 1:
        return "documented_singleton",None
    distinct = {}
    for w, bag in sorted(bags.items()):
        if w==widths:
            continue
        support = surfaces(prefix,bag,suffix,stock,known,audit)
        assert word in support
        if len(support)==n and support!=selected:
            distinct.setdefault(support,bag)
        budget()
    if not distinct:
        return "no_distinct_match",None
    return "paired",(n,doc,tuple(b for _,b in sorted(distinct.items())),
                     sha256(encode([selected,sorted(distinct)])).hexdigest())


def group_record(rows, models, stock, audit, budget):
    counts = Counter(dict.fromkeys(DISPOSITIONS,0))
    results = []
    stamp = sha256()
    index = intact.fixed.typed.INDEX
    for r in rows:
        actual = r["word"]
        if len(actual)<6:
            counts["short"] += 1
            continue
        atoms = tuple(tuple(index[c] for c in a) for a in r["parts"])
        word = tuple(index[c] for c in actual)
        assert intact.flatten(atoms)==word
        left,right = intact.edge_chunks(atoms),intact.edge_chunks(atoms[::-1])
        if len(atoms)-left-right<2:
            counts["too_few_chunks"] += 1
            continue
        body = atoms[left:-right]
        prefix,suffix = intact.flatten(atoms[:left]),intact.flatten(atoms[-right:])
        disposition, match = pair_class(word,prefix,body,suffix,stock,audit,budget)
        counts[disposition] += 1
        if match is None:
            continue
        n,doc,alternates,signatures = match
        known = word in stock
        score = models[r["role"]]
        gains = []
        for bag in (doc,*alternates):
            _, cardinality,values = score(word,prefix,bag,suffix,known)
            assert cardinality==n
            gains.append(values[1]-values[0])
        results.append([known,gains[0],fsum(gains[1:])/len(alternates),len(alternates),n])
        stamp.update(encode([r["locus"],r["i"],r["role"],signatures]))
        budget()
    assert counts.total()==len(rows) and counts["paired"]==len(results)
    return dict(counts=dict(counts),words=len(rows),rows=results,identity_sha256=stamp.hexdigest())


def summarize(book,panel,seed,audit):
    windows = {}
    for g,r in book.items():
        rr = [z for z in r["rows"] if panel=="FULL" or z[0]==(panel=="FAMILIAR")]
        if rr:
            windows[g] = rr
    pairs = sum(map(len,windows.values()))
    limits = PANELS[panel]
    measures = (
        ("DOCUMENTED", lambda z: z[1]),
        ("ARTIFICIAL", lambda z: z[2]),
        ("DIFFERENCE", lambda z: z[1]-z[2]),
    )
    ok = pairs>=limits[0] and len(windows)>=limits[1]
    tests = {}
    for j,(name,measure) in enumerate(measures):
        values = {g:fsum(map(measure,rr))/len(rr) for g,rr in windows.items()}
        tests[name] = (intact.memory.infer(values,seed+j,audit,MARGIN)
                       if ok else dict(status="UNASSESSABLE"))
    return dict(words=pairs,groups=len(windows),tests=tests)


def verdict(views):
    outcomes = [v["panels"]["UNFAMILIAR"]["tests"]["DIFFERENCE"]["status"] for v in views.values()]
    if "UNASSESSABLE" in outcomes:
        return "UNASSESSABLE_WIDTH_MATCHED_UNFAMILIAR"
    if outcomes == ["NEGATIVE","NEGATIVE"]:
        return "DOCUMENTED_CUTS_REDUCE_LONGER_CHOICE_MORE"
    if outcomes == ["POSITIVE","POSITIVE"]:
        return "ARTIFICIAL_CUTS_REDUCE_LONGER_CHOICE_MORE"
    if outcomes == ["EQUIVALENT","EQUIVALENT"]:
        return "DOCUMENTED_AND_ARTIFICIAL_RANGES_EQUIVALENT"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    recorded = intact.grouped.input_rows(raw,entries,audit,budget)
    views = {}
    for vi,v in enumerate(VIEWS):
        rows = recorded[v]
        assert len(rows)==(5000,12676)[vi]
        groups = defaultdict(list)
        for row in rows:
            groups[row["group"]].append(row)
        book, fits = {},{}
        for fold in range(5):
            build = [r for r in rows if r["fold"]!=fold]
            train = {r["group"] for r in build}
            held = {g for g in groups if folds[g]==fold}
            assert train and held and not train&held and train|held==set(groups)
            models,stock,evidence = intact.fit(build,audit,budget)
            fits[str(fold)] = dict(train=sorted(train),held=sorted(held),words=len(build),evidence=evidence,
                                   stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=fold))
            for g in sorted(held):
                assert g not in book
                book[g] = group_record(groups[g],models,stock,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pairs=book[g]["counts"]["paired"]))
        assert set(groups)==set(book)
        panels={name:summarize(book,name,2187000+1000*vi+100*j,audit) for j,name in enumerate(PANELS)}
        views[v] = dict(full_words=len(rows),panels=panels,ledger=book,fits=fits)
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

def brute_pair(word,prefix,body,suffix,stock):
    widths = tuple(map(len,body))
    middle = intact.flatten(body)
    sets = {}
    for lens in set(permutations(widths)):
        ends = (0,*accumulate(lens))
        parts = tuple(middle[a:b] for a,b in zip(ends,ends[1:]))
        sets[lens] = frozenset(p for order in permutations(parts)
                               if ((p:=prefix+intact.flatten(order)+suffix) in stock)==(word in stock))
    doc = sets[widths]
    return doc,{s for s in sets.values() if s!=doc and len(s)==len(doc)}


def qualify():
    import numpy as np
    intact.qualify()
    prefix,suffix = (6,7),(8,9)
    checks = 0
    for letters in product(range(2),repeat=5):
        for widths in ((3,1,1),(1,2,2),(1,3,1)):
            body = chunks(letters,widths,True)
            word = prefix+letters+suffix
            for stock in (set(),{word,prefix+letters[::-1]+suffix}):
                doc,matches = brute_pair(word,prefix,body,suffix,stock)
                for audit in (False,True):
                    status,result = pair_class(word,prefix,body,suffix,stock,audit,lambda:None)
                    if len(doc)==1:
                        assert status=="documented_singleton"
                    elif matches:
                        assert status=="paired" and result[0]==len(doc)
                        assert set(frozenset(surfaces(prefix,b,suffix,stock,word in stock,audit))
                                   for b in result[2])==matches
                    else:
                        assert status=="no_distinct_match"
                    checks += 1
    for widths,want in (((1,1,1,2,3,4),"layout_cap"),((1,)*8+(2,),"work_cap")):
        mid = tuple(range(sum(widths)))
        w = prefix+mid+suffix
        assert pair_class(w,prefix,chunks(mid,widths,False),suffix,set(),False,lambda:None)[0]==want
        checks += 1
    middle = (0,1,2,3)
    word = prefix+middle+suffix
    logt = np.zeros((2,10,10,10))
    logt[1,0,1,2] = 2.
    stock = {word,prefix+(3,0,1,2)+suffix,prefix+(1,2,3,0)+suffix}
    for known in (set(),stock):
        for audit in (False,True):
            disposition,record = pair_class(word,prefix,((0,1,2),(3,)),suffix,known,audit,lambda:None)
            assert disposition=="paired" and record[0]==2 and len(record[2])==1
            score = intact.score_model(logt,(np.zeros(10),{}),known,audit,lambda:None)
            effects = [score(word,prefix,b,suffix,word in known)[2] for b in (record[1],*record[2])]
            gain = [p[1]-p[0] for p in effects]
            assert abs(gain[0])<1e-12 and gain[1]>.6
            checks += 1
    return checks


def fixture():
    from itertools import cycle

    middle_triples = tuple(''.join(part) for part in permutations('abcdghkl',3))
    last_signs = 'emnoptuvwxz'
    patterns = tuple((abc,d) for abc in middle_triples for d in last_signs)
    words = {(v,fold):cycle(patterns[fold::5]) for v in ('ZL','IT') for fold in range(5)}
    symbol_ids = (a+b for a in 'BCDEFGHIJKLMNOPQRSTUVWXY' for b in '123456789abcdefghijklmnopqrstuvwxyz')
    symbols = {part:next(symbol_ids) for part in ('qr','sy',*last_signs,*middle_triples)}
    for row, split, folds in intact.grouped.owned_records():
        tokens,units,spans = (row[k].copy() for k in ("tokens","units","spans"))
        for i in range(1,len(tokens)):
            abc,d = next(words[row["source"],row["fold"]])
            atom = ("qr",abc,d,"sy")
            codes = [symbols[x] for x in atom]
            ends = (0,*accumulate(map(len,atom)))
            tokens[i],units[i] = "".join(atom),codes
            spans[i] = [dict(code=x,start=j,end=k,rule_line=1)
                        for x,j,k in zip(codes,ends[:-1],ends[1:],strict=True)]
        yield row | dict(tokens=tokens,units=units,spans=spans),split,folds


def owned():
    folder = OUT+"/owned/"+str(time.time_ns())
    base.write(folder+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        count = qualify()
        p = folder+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        digest = base.sha(p)
        run_once(p,digest,split,folds,folder,False,"0"*40,True)
        intact.verify_producer_receipt(folder,"0"*40,p)
        receipt = run_once(p,digest,split,folds,folder,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result = base.readgz(folder+"/producer.json.gz")
        assert all(v["panels"]["UNFAMILIAR"]["words"]>=100 and v["panels"]["UNFAMILIAR"]["groups"]>=15
                   for v in result["views"].values())
    except BaseException as error:
        base.write(folder+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(folder+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,finite_case_checks=count,
        planted="two matched surfaces with only the alternate ordering changing the planted internal triple"))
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
        intact.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
