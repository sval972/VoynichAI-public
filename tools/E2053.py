"""Look for shared follower contexts around native one-for-two relatives."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2034 as inventory, E2037 as invented, E2051 as direction

base, page, encode = inventory.base, inventory.page, inventory.encode
bridge, ref, markers = inventory.bridge, inventory.ref, inventory.markers
SOURCE, VIEWS, MAPS = inventory.SOURCE, inventory.VIEWS, inventory.MAPS
OUT = "results/E2053"
REG = "data/metadata/E2053_registration.json"
PROTOCOL = "experiments/E2053_FOLLOWER_CONTEXT_PROTOCOL.md"
CODE = "tools/E2053.py"
HARD_SECONDS = 240
METRICS = ("REPLACE", "INSERT", "REPLACE_MINUS_INSERT", "EXACT")
SCALE = 10**12


def pack(value):
    """Enclose one rate by adjacent fixed-point grid values, or an exact grid point."""
    integer, rest = divmod(value.numerator * SCALE, value.denominator)
    return [F(integer,SCALE), F(integer+bool(rest),SCALE)]


def bundles(positions, familiar, widths):
    edges = []
    for i in range(0,len(positions)-1,2):
        focal, next_ = positions[i:i+2]
        assert focal.line==next_.line and (focal.index,next_.index)==(i,i+1)
        if focal.word in familiar:
            state = (focal.cell[1], *widths[focal.word], next_.cell[1], *widths[next_.word])
            edges.append((state, focal.word, next_.word))
    return edges


def line_stock(lines):
    roster = {}
    for line, observations in lines.items():
        result = defaultdict(Counter)
        for state, focus, following in observations:
            result[state][focus,following] += 1
        roster[line] = result
    return roster


def cells(lines, seqs, axis, audit, budget):
    table = defaultdict(lambda: [[0,0,0,0],[0,0,0,0]])
    forms = seqs[axis]

    @lru_cache(maxsize=32768)
    def event(a,b):
        x,y = forms[a],forms[b]
        width = len(x)-len(y)
        if width == 0:
            return 3 if a==b else 0
        if width == -1:
            return direction.relation(x,y,audit)
        if width == 1:
            return direction.relation(y,x,audit)
        return 0

    def line_pair(a,b):
        return (a,b) if a<=b else (b,a)

    pair_count = 0
    if audit:
        for (_,a),(_,b) in combinations(lines.items(),2):
            budget()
            for x,w,c in a:
                for y,v,d in b:
                    pair_count += 1
                    if abs(x[axis+1]-y[axis+1])>1:
                        continue
                    k = int(forms[c][-1]==forms[d][-1])
                    z = table[line_pair(x,y)][k]
                    z[0] += 1
                    e = event(w,v)
                    if e:
                        z[e] += 1
    else:
        aggregated = line_stock(lines)
        for a,b in combinations(aggregated.values(),2):
            budget()
            for x,stock in a.items():
                for y,other in b.items():
                    pair_count += stock.total()*other.total()
                    if abs(x[axis+1]-y[axis+1])>1:
                        continue
                    symmetric = table[line_pair(x,y)]
                    for (w,c),n in stock.items():
                        for (v,d),m in other.items():
                            k = int(forms[c][-1]==forms[d][-1])
                            z = symmetric[k]
                            z[0] += n*m
                            e = event(w,v)
                            if e:
                                z[e] += n*m
    # Rows have context unequal, context equal. Cells with one mode have no matched effect.
    coverage = [sum(a[i]+b[i] for a,b in table.values()) for i in range(4)]
    matched = [[list(x),list(y),*rows] for (x,y),rows in sorted(table.items()) if all(z[0] for z in rows)]
    assert all(0<=sum(r[1:])<=r[0] for _,_,a,b in matched for r in (a,b))
    assert coverage[0] <= pair_count and sum(coverage[1:]) <= coverage[0]
    return dict(pairs=pair_count, admitted=coverage, matched=matched)


def assessment(ledger, m, axis, audit, seed):
    scores = {k:{} for k in METRICS}
    total = dict.fromkeys(("pairs","one_apart","equal","matches"),0)
    admitted = [0,0,0,0]
    tally = {k:dict(groups=0,mass=0,event_pairs=[0,0],event_groups=[0,0]) for k in ("REPLACE","INSERT","EXACT")}
    by_group = {}
    for group, pages in ledger.items():
        n = [0,0]
        weighted = [[F(),F()] for _ in range(3)]
        event_counts = [[0,0] for _ in range(3)]
        for row in pages.values():
            part = row["maps"][m]
            total["pairs"] += part["pairs"]
            for i,count in enumerate(part["admitted"]):
                admitted[i] += count
            for x,y,a,b in part["matched"]:
                adjacent = abs(x[axis+1]-y[axis+1])
                assert adjacent in (0,1)
                total["one_apart" if adjacent else "equal"] += 1
                same = min(a[0],b[0])
                n[adjacent] += same
                metrics = (0,1) if adjacent else (2,)
                for j in metrics:
                    weighted[j][0] += F(same*a[j+1],a[0])
                    weighted[j][1] += F(same*b[j+1],b[0])
                    event_counts[j][0] += a[j+1]
                    event_counts[j][1] += b[j+1]
        by_group[group] = dict(common=n,event_counts=event_counts)
        total["matches"] += sum(n)
        for j,k in enumerate(("REPLACE","INSERT","EXACT")):
            scale = n[int(j!=2)]
            if not scale:
                continue
            t = tally[k]
            t["groups"] += 1
            t["mass"] += scale
            for i,c in enumerate(event_counts[j]):
                t["event_pairs"][i] += c
                t["event_groups"][i] += int(c>0)
            delta = 1000*(weighted[j][1]-weighted[j][0])/scale
            scores[k][group] = pack(delta)
        if n[1]:
            x,y = [1000*(weighted[j][1]-weighted[j][0])/n[1] for j in range(2)]
            scores["REPLACE_MINUS_INSERT"][group] = pack(x-y)
    support = {k:r | dict(passes=r["groups"]>=20 and r["mass"]>=1000 and
                            min(r["event_pairs"])>=50 and min(r["event_groups"])>=10)
               for k,r in tally.items()}
    support["REPLACE_MINUS_INSERT"] = dict(passes=all(support[x]["passes"] for x in METRICS[:2]))
    contrasts = {}
    for i,k in enumerate(METRICS):
        test = contrasts[k] = dict(status="UNASSESSABLE", support=support[k])
        if support[k]["passes"]:
            effect = inventory.roles.statistic(scores[k],seed+i,audit,F(1))
            test.update(status=inventory.replacement.decision(effect),effect=effect)
    return dict(contrasts=contrasts,groups=by_group,admitted=admitted,geometrical=total)


def outcome(panels):
    main = [p["contrasts"]["REPLACE"]["status"] for p in panels]
    diff = [p["contrasts"]["REPLACE_MINUS_INSERT"]["status"] for p in panels]
    if all(x=="POSITIVE" for x in main+diff):
        return "SELECTIVE_CONTEXT_EXCESS"
    if all(x=="NEGATIVE" for x in main+diff):
        return "SELECTIVE_CONTEXT_DEFICIT"
    if all(x=="EQUIVALENT" for x in main+diff):
        return "PLACEMENT_EQUIVALENT"
    return "UNASSESSABLE" if "UNASSESSABLE" in main+diff else "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for vi,v in enumerate(VIEWS):
        canonical,inverse = {},{}
        pages = defaultdict(lambda:defaultdict(dict))
        n_words = 0
        for locus,row in sorted(entries[v].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
            pages[row["group"]][row["page"]][locus] = tuple(ref.half.span(locus,row["tokens"]))
            n_words += len(row["tokens"])
        if not owned:
            assert (len(entries[v]),n_words)==((682,5682),(1575,14251))[vi]
        maps = ({w:tuple(w) for w in canonical},canonical)
        widths = {w:(len(w),len(x)) for w,x in canonical.items()}
        ledger, fits = {}, {}
        for f in sorted({folds[g] for g in pages}):
            stocks = {w.word for g,book in pages.items() if folds[g]!=f for lines in book.values()
                      for r in lines.values() for w in r}
            fits[str(f)] = dict(familiar_types=len(stocks),
                                familiar_sha=sha256(encode(sorted(stocks))).hexdigest())
            for g,book in sorted(pages.items()):
                if folds[g]!=f:
                    continue
                dest = ledger[g] = {}
                for p,lines in sorted(book.items()):
                    chosen = {l:bundles(rows,stocks,widths) for l,rows in lines.items()}
                    dest[p] = dict(focals=sum(map(len,chosen.values())), original_lines=len(lines),
                                   maps={m:cells(chosen,maps,i,audit,budget) for i,m in enumerate(MAPS)})
                    assert len({x["pairs"] for x in dest[p]["maps"].values()})==1
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,fold=f,pages=len(book)))
        panels = {m:assessment(ledger,m,i,audit,2053000+100*vi+10*i) for i,m in enumerate(MAPS)}
        views[v] = dict(ledger=ledger,panels=panels,fits=fits,strict_lines=len(entries[v]),strict_words=n_words)
    return dict(outcome=outcome([p for v in views.values() for p in v["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    big = 3 ** 13000
    huge = F(big - 1, -(big + 17))
    for q in (huge, -huge, F(2,5), F(1,3), -F(1,3)):
        a,b = pack(q)
        assert a<=q<=b and b-a<=F(1,SCALE)
    own = ["abc","abc","arc","zz","xxcd","www","axxc","wvw","abxc","wzx","arc","www"]
    widths = {x:(len(x),len(x)) for x in own}
    seqs = {w:tuple(w) for w in own}
    pos = tuple(ref.half.span("owned.0",own))
    b = bundles(pos,set(own),widths)
    assert len(b)==6 and all(focal==own[2*i] and context==own[2*i+1] for i,(_,focal,context) in enumerate(b))
    assert len(bundles(pos,{"abc","arc"},widths))==3
    x,y = (1,3,3,1,3,3),(1,4,4,1,3,3)
    toy = {"left":[(x,"abc","www"),(x,"abc","wzx")],
           "right":[(y,"axxc","www"),(y,"abxc","wzx")]}
    a = cells(toy,(seqs,seqs),0,False,lambda:None)
    assert a==cells(toy,(seqs,seqs),0,True,lambda:None)
    assert a["matched"][0][2:]==[[2,1,1,0],[2,1,1,0]]
    assert assessment({},MAPS[0],0,False,2053000)["contrasts"]["REPLACE"]["status"]=="UNASSESSABLE"
    for expected in (1,-1,0):
        lower = [200,0,100,0]
        upper = [200,100,0,0]
        if expected<0:
            lower,upper=upper,lower
        if not expected:
            lower=upper=[200,75,75,0]
        balanced = [[list(x),list(y),lower,upper],[list(x),list(y),[200,100,100,0],[200,100,100,0]]]
        data = dict(pairs=800,admitted=[800,275,275,0],matched=balanced)
        rows = {str(g):{"p":{"maps":{MAPS[0]:data}}} for g in range(20)}
        for audit in (False,True):
            p = assessment(rows,MAPS[0],0,audit,2053000)["contrasts"]["REPLACE"]
            assert p["status"]==("POSITIVE" if expected>0 else "NEGATIVE" if expected<0 else "EQUIVALENT")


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
                position = int(r["locus_id"].rsplit(".",1)[1])
                # This older invented fixture otherwise ends almost all follower words in r.
                last = "j" if position%3==0 else "k"
                word_codes = {c:"A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in ("j","k")}
                words = r["tokens"].copy()
                units = r["units"].copy()
                spans = r["spans"].copy()
                for i in range(1,len(words),2):
                    words[i] = words[i][:-1] + last
                    units[i] = units[i][:-1] + [word_codes[last]]
                    spans[i] = spans[i][:-1] + [spans[i][-1] | dict(code=word_codes[last])]
                f.write(encode(r | dict(tokens=words,units=units,spans=spans)))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(x["geometrical"]["matches"]>0
                   for v in result["views"].values() for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact intervals on the fixed storage grid even with large signed ratios",
                "same, different, and forced successor contexts and known directional outcomes",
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
