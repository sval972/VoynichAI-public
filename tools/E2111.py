"""Ask whether added sign-choice history helps order intact documented units."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from math import fsum, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2109 as inventory

fixed, grouped, memory = inventory.fixed, inventory.grouped, inventory.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
MARGIN = fixed.MARGIN
OUT = "results/E2111"
REG = "data/metadata/E2111_registration.json"
PROTOCOL = "experiments/E2111_INTACT_SIGN_GROUP_ORDER_PROTOCOL.md"
CODE = "tools/E2111.py"
PANELS = {"UNFAMILIAR":(150,15), "FULL":(300,20), "FAMILIAR":(150,15), "UNFAMILIAR_MATCHED":(150,15)}
MAX_ORDERS = inventory.MAX_ORDERS


def edge_chunks(atoms):
    width = 0
    for i, atom in enumerate(atoms, 1):
        width += len(atom)
        if width >= 2:
            return i
    raise AssertionError("fewer than two typed signs")


def flatten(atoms):
    return tuple(c for atom in atoms for c in atom)


def inside_increment(atoms, laws):
    return fsum(laws[1,a,b,c]-laws[0,a,b,c] for atom in atoms
                for a,b,c in zip(atom,atom[1:],atom[2:]))


def score_model(logt, logp, stock, audit, budget):
    background, widths = logp

    def weights(words):
        width = words.shape[1]
        middle = words[:,2:-2]
        pos = widths.get(width)
        position = (background[middle] if pos is None else pos[np.arange(width-4)[None,:],middle])
        edges = logt[:,words[:,:-2],words[:,1:-1],words[:,2:]]
        if audit:
            position, edges = position[:,::-1], edges[:,:,::-1]
        return (position.sum(axis=1) + edges.sum(axis=2)).T

    @lru_cache(maxsize=8000)
    def partition(prefix, bag, suffix):
        budget()
        total = inventory.permutations_count(bag)
        assert 1 <= total <= MAX_ORDERS
        unique = set()
        generated = 0
        for atoms in inventory.multiset_orders(bag,audit):
            generated += 1
            unique.add(prefix+flatten(atoms)+suffix)
        assert generated == total
        words = sorted(unique)
        known = np.array([w in stock for w in words])
        weights_all = weights(np.array(words,dtype=np.intp))
        result = []
        for mask in (~known,known):
            selected = weights_all[mask]
            if not len(selected):
                result.append((0,None))
                continue
            top = selected.max(axis=0)
            values = np.exp2(selected-top)
            denom = np.array([fsum(p) for p in values.T]) if audit else values.sum(axis=0)
            result.append((len(selected),top+np.log2(denom)))
        assert sum(z[0] for z in result) == len(words)
        return len(words), result

    def compare(word,prefix,bag,suffix,familiar):
        distinct, both = partition(prefix,bag,suffix)
        count, norm = both[familiar]
        assert count and familiar == (word in stock)
        scores = weights(np.array([word],dtype=np.intp))[0]-norm
        assert np.max(scores)<1e-9
        if count == 1:
            assert np.max(np.abs(scores))<1e-9
            return distinct,count,(0.,0.)
        return distinct,count,tuple(min(0.,x) for x in scores)
    return compare


def fit(rows, audit, budget):
    alphabet, index = fixed.typed.ALPHABET, fixed.typed.INDEX
    stock = {tuple(index[c] for c in row["word"]) for row in rows}
    by_role = defaultdict(list)
    for row in rows:
        by_role[row["role"]].append(tuple(index[c] for c in row["word"]))
    models, counts = {}, {}
    for role, words in sorted(by_role.items()):
        _, laws = grouped.transitions(words, alphabet, audit)
        direct, hybrids = inventory.factor.crossed(laws, audit)
        # Both models use longer continuation. Only the conditional choice row changes.
        short_long = np.stack((hybrids[0], direct[1]))
        position = inventory.position_fit(words, len(alphabet), audit)
        models[role] = score_model(np.log2(short_long), position, stock, audit, budget)
        counts[role] = len(words)
        budget()
    evidence = dict(stock_size=len(stock), role_counts=counts)
    return models, stock, evidence


def group_record(rows,models,stock,budget):
    index = fixed.typed.INDEX
    counts = dict(short=0,empty_or_one_chunk=0,invariant=0,capped=0,singleton=0,informative=0,
                  unfamiliar=0,familiar=0,collisions=0,unfamiliar_literal_capped=0,unfamiliar_matched=0)
    records = defaultdict(list)
    identity = sha256()
    for j,row in enumerate(rows):
        if j % 256 == 0:
            budget()
        actual = row["word"]
        if len(actual)<6:
            counts["short"]+=1
            continue
        word = tuple(index[c] for c in actual)
        atoms = tuple(tuple(index[c] for c in atom) for atom in row["parts"])
        assert word == flatten(atoms)
        left,right = edge_chunks(atoms),edge_chunks(atoms[::-1])
        if len(atoms)-left-right < 2:
            counts["empty_or_one_chunk"]+=1
            continue
        middle = atoms[left:-right]
        prefix,suffix = flatten(atoms[:left]),flatten(atoms[-right:])
        bag = tuple(sorted(middle))
        permutations = inventory.permutations_count(bag)
        if permutations == 1:
            counts["invariant"]+=1
            continue
        if permutations > MAX_ORDERS:
            counts["capped"]+=1
            continue
        familiar = word in stock
        score = models[row["role"]]
        distinct,n,block = score(word,prefix,bag,suffix,familiar)
        assert n<=distinct<=permutations
        counts["collisions"]+=int(distinct<permutations)
        if n == 1:
            counts["singleton"]+=1
            continue
        panel = "FAMILIAR" if familiar else "UNFAMILIAR"
        counts[panel.lower()]+=1
        counts["informative"]+=1
        point = dict(INTACT=block)
        records[panel].append(point)
        records["FULL"].append(point)
        letters = None
        if not familiar:
            typed_bag = tuple(sorted((c,) for c in flatten(middle)))
            typed_orders = inventory.permutations_count(typed_bag)
            if typed_orders>MAX_ORDERS:
                counts["unfamiliar_literal_capped"]+=1
            else:
                width_count,letter_n,letters = score(word,prefix,typed_bag,suffix,False)
                assert width_count==typed_orders and letter_n>=n
                assert all(a<=b+1e-9 for a,b in zip(letters,block,strict=True))
                records["UNFAMILIAR_MATCHED"].append(dict(INTACT=block,LITERAL=letters))
                counts["unfamiliar_matched"]+=1
        identity.update(encode([row["locus"],row["i"],row["role"],sha256(encode(atoms)).hexdigest(),
                                n,distinct,permutations,len(prefix),len(suffix),familiar,letters is not None]))
    dispositions = ("short","empty_or_one_chunk","invariant","capped","singleton","informative")
    assert sum(counts[k] for k in dispositions)==len(rows)
    assert counts["informative"]==counts["unfamiliar"]+counts["familiar"]
    assert counts["unfamiliar"]==counts["unfamiliar_literal_capped"]+counts["unfamiliar_matched"]
    book = {}
    for p in PANELS:
        arms = ("INTACT","LITERAL") if p=="UNFAMILIAR_MATCHED" else ("INTACT",)
        selected = records[p]
        book[p] = dict(n=len(selected),sums={k:[fsum(r[k][j] for r in selected) for j in range(2)] for k in arms})
    return dict(panels=book,counts=counts,all_words=len(rows),identity_sha256=identity.hexdigest())


def assess(book,panel,seed,audit):
    cells = {g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    slots,groups = sum(r["n"] for r in cells.values()),len(cells)
    nt,gt = PANELS[panel]
    ok = slots>=nt and groups>=gt
    effects = {g: {k:(z[1]-z[0])/r["n"] for k,z in r["sums"].items()} for g,r in cells.items()}
    arms = ("INTACT","LITERAL","INTACT_MINUS_LITERAL") if panel=="UNFAMILIAR_MATCHED" else ("INTACT",)
    for values in effects.values():
        if "LITERAL" in values:
            values["INTACT_MINUS_LITERAL"] = values["INTACT"] - values["LITERAL"]
    tests = {k:memory.infer({g:z[k] for g,z in effects.items()},seed+j,audit,MARGIN) if ok else
                dict(status="UNASSESSABLE") for j,k in enumerate(arms)}
    return dict(support=dict(slots=slots,groups=groups,passes=ok),tests=tests)


def verdict(views):
    status = tuple(v["panels"]["UNFAMILIAR"]["tests"]["INTACT"]["status"] for v in views.values())
    if "UNASSESSABLE" in status:
        return "UNASSESSABLE"
    outcomes = {"POSITIVE":"CROSS_GROUP_CHOICE_GAIN", "EQUIVALENT":"PRACTICAL_PARITY",
                "NEGATIVE":"SHORT_CHOICE_FAVORED"}
    return outcomes.get(status[0],"OPEN_OR_MIXED") if status[0]==status[1] else "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    recorded=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=recorded[v]
        assert len(rows)==(5000,12676)[vi]
        ids=sorted({r["fold"] for r in rows})
        assert len(ids)==5
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book,fits={},{}
        for h in ids:
            build=[r for r in rows if r["fold"]!=h]
            train={r["group"] for r in build}
            held={g for g in groups if folds[g]==h}
            assert train and held and not train&held and train|held==set(groups)
            models,stock,evidence=fit(build,audit,budget)
            fits[str(h)]=dict(train=sorted(train),held=sorted(held),train_slots=len(build),fit=evidence,
                              stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            for g in sorted(held):
                assert g not in book
                book[g]=group_record(groups[g],models,stock,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["counts"]["informative"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2111000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)
def qualify():
    from itertools import permutations
    inventory.qualify()
    short = np.tile([.3,.5,.2],(3,2,1))
    long = np.array([[[.2,.6,.2],[.4,.1,.5]],
                     [[.54,.36,.1],[.02,.38,.6]],
                     [[.35,.25,.4],[.55,.15,.3]]])
    laws = np.stack((short,long))
    background = [.51,.49]
    roles = (np.log2(background),{})
    prefix,suffix = (1,0,1),(1,0)
    bag = tuple(sorted(((0,),(0,0),(1,),(1,0,1))))
    layouts = sorted(set(permutations(bag)))
    words = sorted({prefix+flatten(order)+suffix for order in layouts})
    assert 1<len(words)<len(layouts)==24
    assert edge_chunks(((0,), (1,0),(1,)))==2
    assert edge_chunks(((0,0,1),(1,)))==1
    stock = set(words[::3])
    assert 1<len(stock)<len(words)-1
    for audit in (False,True):
        logt = np.log2(laws)
        compare = score_model(logt,roles,stock,audit,lambda:None)
        shifts = [inside_increment((prefix,*order,suffix),logt) for order in layouts]
        assert all(x==shifts[0] for x in shifts) and abs(shifts[0])>.1
        for word in words:
            familiar = word in stock
            options = [x for x in words if (x in stock)==familiar]
            distinct,n,scores = compare(word,prefix,bag,suffix,familiar)
            assert distinct==len(words) and n==len(options)
            for k in range(2):
                def weight(w):
                    return prod(background[c] for c in w[2:-2])*prod(
                        laws[k,a,b,c] for a,b,c in zip(w,w[1:],w[2:]))
                assert abs(2.**scores[k]-weight(word)/fsum(map(weight,options))) < 1e-13
        assert assess({},"UNFAMILIAR",2111000,audit)["tests"]["INTACT"]["status"]=="UNASSESSABLE"
    for status,outcome in (("POSITIVE","CROSS_GROUP_CHOICE_GAIN"),("EQUIVALENT","PRACTICAL_PARITY"),
                           ("UNASSESSABLE","UNASSESSABLE")):
        hit = {v:dict(panels={"UNFAMILIAR":dict(tests={"INTACT":dict(status=status)})}) for v in VIEWS}
        assert verdict(hit)==outcome


def verify_producer_receipt(out, freeze, expected_path):
    fixed.verify_producer_receipt(out, freeze, expected_path)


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
        assert len(encode(result)) < 8 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in grouped.owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("UNFAMILIAR","UNFAMILIAR_MATCHED"))
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exhaustive typed-surface deduplication and normalized membership",
                     "wholly inside-chunk increment invariant across orders",
                     "full invented disjoint fit and matched unfamiliar ordering"]))
    print(out + "/qualification.json")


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
        verify_producer_receipt(OUT, freeze, next(iter(SOURCE)))
    result = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
