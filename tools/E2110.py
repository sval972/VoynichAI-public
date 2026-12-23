"""Decompose gains for predicting inventory and ordering the same held words."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2109 as inventory

fixed, grouped, memory = inventory.fixed, inventory.grouped, inventory.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
MARGIN, PANELS = fixed.MARGIN, inventory.PANELS
OUT = "results/E2110"
REG = "data/metadata/E2110_registration.json"
PROTOCOL = "experiments/E2110_INVENTORY_ORDER_DECOMPOSITION_PROTOCOL.md"
CODE = "tools/E2110.py"
PARTS = ("ALL", "BAG", "ORDER")


def cell(word):
    return len(word), word[:2], word[-2:]


def full_model(laws, positions, stock, m, audit):
    legal = laws[:,:m,:,:m]
    log_background, log_widths = positions
    background = np.exp2(log_background)
    by_width = {n:np.exp2(table) for n,table in log_widths.items()}
    known = defaultdict(list)
    for word in sorted(stock):
        if len(word) >= 6:
            known[cell(word)].append(word)

    @lru_cache(maxsize=2000)
    def pos(width):
        if width in by_width:
            return by_width[width]
        return np.broadcast_to(background, (width-4, m))

    @lru_cache(maxsize=15000)
    def weight(word):
        prod_pos = np.prod([pos(len(word))[j,c] for j,c in enumerate(word[2:-2])])
        seq = np.array([legal[:,a,b,c] for a,b,c in zip(word,word[1:],word[2:])])
        return prod_pos*np.prod(seq[::-1] if audit else seq, axis=0)

    @lru_cache(maxsize=12000)
    def tail(width, suffix):
        a,b = suffix
        masses = [legal[:,:,:,a]*legal[:,:,a,b][:,None,:]]
        for row in pos(width)[::-1]:
            masses.append(np.einsum("kabc,kbc,c->kab",legal,masses[-1],row))
        return tuple(reversed(masses))

    @lru_cache(maxsize=6000)
    def forward(width, prefix):
        a,b = prefix
        state = np.zeros((2,m,m))
        state[:,a,b] = 1.
        for row in pos(width):
            state = np.einsum("kab,kabc,c->kbc",state,legal,row)
        return state

    def missing_paths(width, prefix, suffix, familiar):
        trie = {}
        for word in familiar:
            node = trie
            for c in word[2:-2]:
                node = node.setdefault(c,{})
        tails = tail(width,suffix)
        letters = set(range(m))
        arrival = pos(width)

        def visit(subtree, a, b, j):
            if j == width-4:
                return np.zeros(2)
            excluded = sorted(letters-subtree.keys())
            row = legal[:,a,b,:]*arrival[j]
            absent = (row[:,excluded]*tails[j+1][:,b,excluded]).sum(axis=1)
            for c, child in subtree.items():
                absent += row[:,c]*visit(child,b,c,j+1)
            return absent

        return visit(trie,*prefix,0)

    @lru_cache(maxsize=15000)
    def full_partition(key):
        width, prefix, suffix = key
        familiar = known[key]
        a,b = prefix
        tails = tail(width,suffix)
        total = (forward(width,prefix)*tails[-1]).sum(axis=(1,2)) if audit else tails[0][:,a,b]
        assert np.all(total>0.)
        members = [weight(w) for w in familiar]
        inside = np.array([fsum(w[k] for w in members) for k in range(len(laws))])
        unknown_n = m**(width-4)-len(familiar)
        assert unknown_n >= 0
        if not unknown_n:
            assert np.max(np.abs(total-inside)/total) < 1e-9
            return (0,np.zeros_like(total)), (len(familiar),inside)
        outside = total-inside
        if np.any(outside <= total/100):
            # Positive sums over the first departure from any fitting prefix.
            outside = missing_paths(width,prefix,suffix,familiar)
            assert np.max(np.abs(inside+outside-total)/total) < 1e-9
        assert np.all(outside>0.)
        return (unknown_n,outside), (len(familiar),inside)

    def score(word, familiar):
        support, mass = full_partition(cell(word))[familiar]
        assert support and familiar == (word in stock)
        points = weight(word)
        assert np.all(points>0.) and np.all(points<=mass*(1.+1e-9))
        return np.minimum(0.,np.log2(points/mass))
    return score


def fit(rows, audit, budget):
    alphabet,index = fixed.typed.ALPHABET,fixed.typed.INDEX
    stock = {tuple(index[c] for c in row["word"]) for row in rows}
    roles = defaultdict(list)
    for row in rows:
        roles[row["role"]].append(tuple(index[c] for c in row["word"]))
    models = {}
    for role, words in sorted(roles.items()):
        _, laws = grouped.transitions(words,alphabet,audit)
        original,hybrid = inventory.factor.crossed(laws,audit)
        paired = np.stack((hybrid[0],original[1]))
        pos = inventory.position_fit(words,len(alphabet),audit)
        whole = full_model(paired,pos,stock,len(alphabet),audit)
        order = inventory.class_model(np.log2(paired),pos,stock,audit,budget)

        def apply(word,middle,familiar,whole=whole,order=order):
            n, values = order(word,middle,familiar)
            if n == 1:
                return n, (0.,)*4
            conditional = np.array(values[2:])
            complete = whole(word,familiar)
            assert np.max(complete-conditional) < 1e-9
            return n, (*complete,*conditional)
        models[role] = apply
        budget()
    return models,stock,dict(stock_size=len(stock),role_counts={r:len(rows) for r,rows in roles.items()})


def group_record(rows, models, stock, budget):
    book = inventory.group_record(rows,models,stock,budget)
    for data in book["panels"].values():
        a,b,c,d = data["sums"]
        assert max(a-c,b-d) < 1e-8
        data["sums"] = dict(ALL=[a,b],BAG=[a-c,b-d],ORDER=[c,d])
    return book


def assess(book,panel,seed,audit):
    parts = {g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    count, groups = sum(r["n"] for r in parts.values()),len(parts)
    required, needed = PANELS[panel]
    passed = count>=required and groups>=needed
    tests = {}
    for j,name in enumerate(PARTS):
        values = {g:(r["sums"][name][1]-r["sums"][name][0])/r["n"] for g,r in parts.items()}
        tests[name] = memory.infer(values,seed+j,audit,MARGIN) if passed else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=count,groups=groups,passes=passed),tests=tests)


def verdict(views):
    full = [w["panels"]["FULL"]["tests"] for w in views.values()]
    whole,bag,order = (tuple(w[k]["status"] for w in full) for k in PARTS)
    if "UNASSESSABLE" in whole:
        return "UNASSESSABLE"
    pos,eq = ("POSITIVE",)*2,("EQUIVALENT",)*2
    outcomes = {(pos,pos):"INVENTORY_AND_ORDER_GAIN", (pos,eq):"INVENTORY_ONLY_SUPPORTED",
                (eq,pos):"ORDER_ONLY_SUPPORTED", (eq,eq):"PRACTICAL_PARITY"}
    if whole == pos or (whole == eq and (bag,order)==(eq,eq)):
        return outcomes.get((bag,order),"OPEN_OR_MIXED")
    return "OPEN_OR_MIXED"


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
        views[v]=dict(panels={p:assess(book,p,2110000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)
def qualify():
    from itertools import product

    inventory.qualify()
    # The very narrow background cases exercise cancellation-safe complementation.
    for audit in (False,True):
        short = np.tile([.3,.5,.2],(3,2,1))
        long = np.array([[[.2,.6,.2],[.4,.1,.5]],
                         [[.54,.36,.1],[.02,.38,.6]],
                         [[.35,.25,.4],[.55,.15,.3]]])
        laws = np.stack((short,long))
        prefix,suffix = (0,1),(1,0)
        words = [prefix+x+suffix for x in product((0,1),repeat=3)]
        for background in ((.58,.42),(1.-1e-8,1e-8)):
            fitp = np.log2(background)
            positions = (fitp,{})
            stock = {words[0],words[3],words[5],words[6]}
            all_scores = full_model(laws,positions,stock,2,audit)
            in_order = inventory.class_model(np.log2(laws),positions,stock,audit,lambda:None)

            def weight(w):
                value = np.ones(2)
                for a,b,c in zip(w,w[1:],w[2:]):
                    value *= laws[:,a,b,c]
                for c in w[2:-2]:
                    value *= background[c]
                return value

            for word in words:
                familiar = word in stock
                support = [x for x in words if (x in stock)==familiar]
                bag = tuple(sorted(word[2:-2]))
                same = [x for x in support if tuple(sorted(x[2:-2]))==bag]
                denom = sum(map(weight,support))
                reported = all_scores(word,familiar)
                assert np.max(np.abs(np.exp2(reported)-weight(word)/denom)) < 1e-13
                n,ordered = in_order(word,bag,familiar)
                assert n == len(same)
                assert np.max(np.abs(np.exp2(reported-np.array(ordered[2:]))-
                                     sum(map(weight,same))/denom)) < 1e-12
        assert assess({}, "FULL", 2110000, audit)["tests"]["BAG"]["status"]=="UNASSESSABLE"
    for labels, expected in [(("POSITIVE","POSITIVE","EQUIVALENT"),"INVENTORY_ONLY_SUPPORTED"),
                             (("POSITIVE","EQUIVALENT","POSITIVE"),"ORDER_ONLY_SUPPORTED"),
                             (("POSITIVE","POSITIVE","POSITIVE"),"INVENTORY_AND_ORDER_GAIN"),
                             (("POSITIVE","OPEN","POSITIVE"),"OPEN_OR_MIXED")]:
        tests={k:dict(status=s) for k,s in zip(PARTS,labels,strict=True)}
        assert verdict({v:dict(panels={"FULL":dict(tests=tests)}) for v in VIEWS})==expected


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
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("FULL","UNFAMILIAR"))
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact same roster and positional factor, nested stock/inventory partitions",
                     "forward and backward unrestricted sums, exhaustive known and unfamiliar",
                     "cancellation-safe positive complement and sign-choice chain rule"]))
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
