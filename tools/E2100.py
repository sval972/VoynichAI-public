"""Test immediate versus more distant ending information at a fixed first sign."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2098 as typed

edge, memory, grouped = typed.edge, typed.memory, typed.grouped
base, page, encode, markers = grouped.base, grouped.page, grouped.encode, grouped.markers
spelling = grouped.spelling
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
OUT = "results/E2100"
REG = "data/metadata/E2100_registration.json"
PROTOCOL = "experiments/E2100_SECOND_SIGN_PREVIOUS_ENDING_PROTOCOL.md"
CODE = "tools/E2100.py"
HARD_SECONDS = 240
MODELS = ("BASE", "IMMEDIATE", "EARLIER")
CONTRASTS = ((1, 0), (2, 0), (1, 2))
MARGINS = {k: edge.MARGINS[k] for k in ("ECHO1", "REPLACEMENT", "UNFAMILIAR")}
PANELS = ("ALL", "NOVEL", "ECHO1", "REPLACEMENT", "UNFAMILIAR")
SCORE_MARGIN = F(1, 100)
ALPHABET, INDEX, STOP = typed.ALPHABET, typed.INDEX, typed.STOP


def histories(rows, audit):
    """Use two actual consecutive recorded noninitial words within each line."""
    if audit:
        lookup = {(r["locus"], r["i"]):r["word"] for r in rows}
        assert len(lookup) == len(rows)
        return [(r, lookup[r["locus"], r["i"]-1], lookup[r["locus"], r["i"]-2])
                for r in rows if (r["locus"], r["i"]-1) in lookup and (r["locus"], r["i"]-2) in lookup]
    tape = defaultdict(list)
    found = []
    for r in rows:
        line, i = r["locus"], r["i"]
        previous = tape[line]
        assert not previous or i > previous[-1][0]
        if len(previous) >= 2 and (previous[-1][0], previous[-2][0]) == (i-1, i-2):
            found.append((r, previous[-1][1], previous[-2][1]))
        previous.append((i,r["word"]))
    return found


def ending_ratios(pairs, alphabet, audit):
    """Fit symmetric-budget tilted second-letter rows for either donor distance."""
    ix = {c:i for i,c in enumerate(alphabet)}
    m = len(ix)
    rows = np.zeros((2,m,m,m), dtype=np.int64)
    for r, near, far in pairs:
        w = r["word"]
        if len(w) >= 2:
            f,b = ix[w[0]],ix[w[1]]
            for lag, donor in enumerate((near,far)):
                rows[lag,ix[donor[-1]],f,b] += 1
    margin = rows.sum(axis=1)
    assert np.array_equal(margin[0],margin[1])
    prior = (margin[0]+.5)/(margin[0].sum(axis=1,keepdims=True)+.5*m)
    total = rows.sum(axis=3,keepdims=True)
    if audit:
        conditional = rows/(total+20.) + prior*(20./(total+20.))
    else:
        conditional = (rows+20.*prior)/(total+20.)
    assert np.max(np.abs(conditional.sum(axis=3)-1.)) < 1e-12
    lam = conditional/prior
    assert lam.min()>0. and np.max(np.abs(np.sum(lam*prior,axis=3)-1.))<1e-12
    return lam, rows


def raw_prefix_mass(start, law, alphabet, cap, audit):
    """Emission of the first two signs and all completions by width and end flag."""
    m = len(start)
    ymask = np.array([c=="y" for c in alphabet])
    masses = np.zeros((cap+1,2,m,m))
    initial = start[:,None] * law[m,:,:m]
    for y in (0,1):
        tail = law[:,:,m] * (ymask==y)
        for remaining in range(cap-1):
            masses[remaining+2,y] = initial * tail[:m]
            if audit:
                tail = np.stack([law[:,b,:m] @ tail[b] for b in range(m)], axis=1)
            else:
                tail = np.einsum("abj,bj->ab",law[:,:,:m],tail[:m])
    return masses


def prefix_families(start, law, alphabet, stock, cap, audit):
    ix = {c:i for i,c in enumerate(alphabet)}
    m = len(ix)
    raw = raw_prefix_mass(start,law,alphabet,cap,audit)
    known = np.zeros_like(raw)
    counts = np.zeros_like(raw,dtype=np.int64)
    bins = defaultdict(list)
    for w in sorted(stock):
        if len(w) >= 2:
            key = (len(w),int(w.endswith("y")),ix[w[0]],ix[w[1]])
            bins[key].append(typed.probability(w,start,law,ix,audit))
    for key, values in bins.items():
        known[key] = fsum(values)
        counts[key] = len(values)
    gap = raw - known
    assert np.all(gap >= -1e-9*raw)
    for n in range(2,cap+1):
        for y in (0,1):
            if n == 2:
                total = np.array([[int(c.endswith("y")==y) for c in alphabet]]*m)
            else:
                total = min((1 if y else m-1) * m**(n-3), len(stock)+1)
            uncovered = total - counts[n,y]
            assert np.all(uncovered >= 0)
            assert np.all(gap[n,y][uncovered>0] > 0.)
            assert np.all(np.abs(gap[n,y][uncovered==0]) <= 1e-9*raw[n,y][uncovered==0])
            gap[n,y][uncovered==0] = 0.
    return np.stack((gap,known),axis=0)


def rescale_table(prefix, lam, audit):
    """Normalize before applying the tilted second-letter factors."""
    # Prefix axes are known, width, y, first, second.
    # End features index the two lag types, ending, first, second.
    totals = prefix.sum(axis=4)
    if audit:
        weighted = np.zeros((len(lam), lam.shape[1], *totals.shape))
        for l, block in enumerate(lam):
            for c, row in enumerate(block):
                weighted[l,c] = (prefix*row).sum(axis=4)
    else:
        weighted = np.einsum("knyfb,lcfb->lcknyf",prefix,lam)
    assert np.all(weighted>=0.)
    assert np.all((weighted>0.) == (totals>0.))
    div = np.ones_like(weighted)
    np.divide(weighted,totals,out=div,where=totals>0.)
    assert np.all(div>0.)
    return div

def fitted(rows, cap, audit, budget):
    _, novelty, shapes, _, shape_proof = edge.fitted(rows, cap, audit, budget)
    stock = {r["word"] for r in rows}
    samples = defaultdict(list)
    pair_rows = defaultdict(list)
    for r in rows:
        samples[r["role"]].append(tuple(INDEX[c] for c in r["word"]))
    for r, near, far in histories(rows,audit):
        pair_rows[r["role"]].append((r,near,far))
    models, evidence = {}, {}
    for role, words in sorted(samples.items()):
        start, laws = grouped.transitions(words,ALPHABET,audit)
        law = laws[1]
        q, _ = typed.project_model(start,law,stock,shapes[role],cap,INDEX,audit)
        prefix = prefix_families(start,law,ALPHABET,stock,cap,audit)
        lam, counts = ending_ratios(pair_rows[role],ALPHABET,audit)
        div = rescale_table(prefix,lam,audit)
        m = len(ALPHABET)
        totals = prefix.sum(axis=4)
        peak = 0.
        for lag in range(2):
            for donor in range(m):
                adjusted = (prefix*lam[lag,donor]).sum(axis=4)/div[lag,donor]
                peak = max(peak,float(np.max(np.abs(adjusted-totals))))
        assert peak < 1e-12
        if cap >= 2:
            for width in range(2,cap+1):
                for y in (0,1):
                    for qflag in (False,True):
                        for known in (False,True):
                            first = [i for i,c in enumerate(ALPHABET) if (c=="q")==qflag]
                            norm = fsum(totals[int(known),width,y,i] for i in first)
                            assert (norm > 0.) == (shapes[role][width,qflag,bool(y),known] > 0.)
        models[role] = q, lam, div
        evidence[role] = dict(training_pairs=len(pair_rows[role]), used=int(counts[0].sum()),
                              donor_margins=counts.sum(axis=(2,3)).tolist(),
                              first_following_matrix=counts[0].sum(axis=0).tolist(),
                              count_signature=sha256(encode(counts.tolist())).hexdigest(),
                              raw_prefix_totals=totals.tolist(), arithmetic_residual=peak)
        budget()

    @lru_cache(maxsize=24000)
    def q(word, role, near, far):
        marginal, lam, div = models[role]
        base_value = marginal(word)
        if len(word) < 2:
            return (base_value,) * len(MODELS)
        n,y,first,second = len(word),int(word.endswith("y")),INDEX[word[0]],INDEX[word[1]]
        known = int(word in stock)
        values = [base_value]
        for lag, donor in enumerate((near,far)):
            index = INDEX[donor]
            factor = lam[lag,index,first,second]/div[lag,index,known,n,y,first]
            values.append(float(base_value*factor))
        assert all(0.<x<=1. for x in values)
        return tuple(values)
    return q, novelty, dict(role=evidence,common_shape=shape_proof)


def group_record(rows, fitted, stock, variants, audit, budget):
    q, novelty, _ = fitted
    targets = histories(rows,audit)
    scores, novel, events = [], [], defaultdict(list)
    proof = sha256()
    changed = [0] * len(CONTRASTS)
    for i, (row, near, far) in enumerate(targets):
        if i % 256 == 0:
            budget()
        word,role = row["word"],row["role"]
        donor = (role,near[-1],far[-1])
        probability = q(word,*donor)
        variables = tuple(log2(p) for p in probability)
        scores.append(variables)
        for j, (a,b) in enumerate(CONTRASTS):
            changed[j] += int(abs(variables[a]-variables[b])>1e-9)
        n = word not in stock
        if n:
            novel.append(variables)
        events["UNFAMILIAR"].append((int(n),(novelty[role],)*len(MODELS)))
        events["ECHO1"].append((int(word==near),q(near,*donor)))
        if near in stock:
            options = variants(near)
            row_masses = [q(w,*donor) for w in options]
            p = tuple(fsum(x[j] for x in row_masses) for j in range(len(MODELS)))
            assert all(0.<=value<=1. for value in p)
            events["REPLACEMENT"].append((int(word in options),p))
        proof.update(encode([row["locus"],row["i"],role,sha256(encode([word,near,far])).hexdigest(),n]))
    def sums(v):
        return [fsum(p[j] for p in v) for j in range(len(MODELS))]
    folded = {name:dict(n=len(items),observed=sum(t[0] for t in items),expected=sums([v[1] for v in items]))
              for name, items in events.items()}
    return dict(all=dict(n=len(scores),sums=sums(scores)),novel=dict(n=len(novel),sums=sums(novel)),
                events=folded,changed=changed,donors_agree=sum(near[-1]==far[-1] for _,near,far in targets),
                all_slots=len(rows),identity_sha256=proof.hexdigest())


def assess(book, name, seed, audit):
    if name in ("ALL", "NOVEL"):
        data = {g: row[name.lower()] for g, row in book.items() if row[name.lower()]["n"]}
        n, k = (1000, 20) if name == "ALL" else (150, 15)
        support = dict(slots=sum(r["n"] for r in data.values()), groups=len(data))
        support["passes"] = support["slots"] >= n and support["groups"] >= k
        tests = {}
        for i, (a, b) in enumerate(CONTRASTS):
            label = MODELS[a] + "_OVER_" + MODELS[b]
            tests[label] = dict(status="UNASSESSABLE")
            if support["passes"]:
                score = {g: (row["sums"][a] - row["sums"][b]) / row["n"] for g, row in data.items()}
                tests[label] = memory.infer(score, seed + i, audit, SCORE_MARGIN)
        return dict(support=support, tests=tests)
    data = {g: row["events"][name] for g, row in book.items() if name in row["events"]}
    count = sum(r["n"] for r in data.values())
    events = sum(r["observed"] for r in data.values())
    event_groups = sum(r["observed"] > 0 for r in data.values())
    supported = count >= 500 and len(data) >= 20
    if name == "REPLACEMENT":
        supported = supported and events >= 20 and event_groups >= 8
    support = dict(slots=count, groups=len(data), events=events, event_groups=event_groups, passes=supported)
    result = dict(support=support, observed=None, expected=None, tests={})
    for i, m in enumerate(MODELS):
        result["tests"][m] = dict(status="UNASSESSABLE")
        if supported:
            rates = {g: (r["observed"] - r["expected"][i]) / r["n"] for g, r in data.items()}
            result["tests"][m] = memory.infer(rates, seed + i, audit, MARGINS[name])
    if data:
        result["observed"] = fsum(r["observed"] / r["n"] for r in data.values()) / len(data)
        result["expected"] = [fsum(r["expected"][i] / r["n"] for r in data.values()) / len(data) for i in range(len(MODELS))]
    return result


def verdict(views):
    panels = [v["panels"]["ALL"]["tests"] for v in views.values()]

    def both(k,s):
        return all(p[k]["status"] == s for p in panels)
    if any(x["status"]=="UNASSESSABLE" for p in panels for x in p.values()):
        return "UNASSESSABLE"
    if both("IMMEDIATE_OVER_BASE","POSITIVE") and both("IMMEDIATE_OVER_EARLIER","POSITIVE"):
        return "IMMEDIATE_ENDING_ADVANTAGE"
    if both("EARLIER_OVER_BASE","POSITIVE") and both("IMMEDIATE_OVER_EARLIER","NEGATIVE"):
        return "EARLIER_ENDING_ADVANTAGE"
    if both("IMMEDIATE_OVER_BASE","POSITIVE") and both("EARLIER_OVER_BASE","POSITIVE"):
        return "ENDING_GAIN_DISTANCE_OPEN"
    if all(both(k,"EQUIVALENT") for k in ("IMMEDIATE_OVER_BASE","EARLIER_OVER_BASE")):
        return "ENDING_TILTS_EQUIVALENT_TO_BASE"
    return "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    recorded = grouped.input_rows(raw, entries, audit, budget)
    views = {}
    for vi,v in enumerate(VIEWS):
        rows = recorded[v]
        assert len(rows)==(5000,12676)[vi]
        cap = max(len(r["word"]) for r in rows)
        ids = sorted({r["fold"] for r in rows})
        assert len(ids)==5
        groups = defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book, fits = {}, {}
        for held in ids:
            build = [r for r in rows if r["fold"]!=held]
            train = {r["group"] for r in build}
            targets = {g for g in groups if folds[g]==held}
            assert train and targets and not train&targets and train|targets==set(groups)
            model = fitted(build,cap,audit,budget)
            stock = {r["word"] for r in build}
            neighbors = memory.neighbors(stock,audit)
            fits[str(held)] = dict(train=sorted(train),held=sorted(targets),train_slots=len(build),
                                   stock_sha256=sha256(encode(sorted(stock))).hexdigest(),fit=model[-1])
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=held))
            for g in sorted(targets):
                assert g not in book
                book[g] = group_record(groups[g],model,stock,neighbors,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["all"]["n"]))
        assert set(book)==set(groups)
        seed=2100000+1000*vi
        views[v]=dict(panels={name:assess(book,name,seed+100*j,audit) for j,name in enumerate(PANELS)},
                      ledger=book,fits=fits,all_slots=len(rows),max_width=cap)
    return dict(views=views,outcome=verdict(views),source_policy_counts=policy,protected_access=False)

def qualify():
    from itertools import product

    tape = [
        dict(locus="a",i=1,word="x"),dict(locus="a",i=2,word="y"),dict(locus="a",i=3,word="z"),
        dict(locus="a",i=5,word="i"),dict(locus="b",i=2,word="q")]
    for audit in (False,True):
        assert [(r["word"],a,b) for r,a,b in histories(tape,audit)]==[("z","y","x")]
    alphabet = tuple("aqy")
    ix = {c:i for i,c in enumerate(alphabet)}
    words = ["".join(p) for n in (1,2,3,4) for p in product(alphabet,repeat=n)]
    pair = [(dict(word=w),a,other) for _ in range(30) for w,a in (("aaa","a"),("aqa","q")) for other in ("a","q")]
    stock = {"aaa","aqa","qa","qy","y","yaaa"}
    sample = [tuple(ix[c] for c in w) for w in ("aaa","aqa","qa","qy","y","yaaa","yay","yaq","qay")]
    for audit in (False,True):
        start, laws = grouped.transitions(sample,alphabet,audit)
        law = laws[1]
        raw = prefix_families(start,law,alphabet,stock,4,audit)
        lam,_ = ending_ratios(pair,alphabet,audit)
        div = rescale_table(raw,lam,audit)
        direct = np.zeros_like(raw)
        checks = np.zeros((2,3,2,5,2,3))
        for w in words:
            if len(w) < 2:
                continue
            n,y,f,b,k = len(w),int(w.endswith("y")),ix[w[0]],ix[w[1]],int(w in stock)
            p = typed.probability(w,start,law,ix,audit)
            direct[k,n,y,f,b] += p
            for lag in range(2):
                for end in range(3):
                    checks[lag,end,k,n,y,f] += p*lam[lag,end,f,b]/div[lag,end,k,n,y,f]
        assert np.max(np.abs(direct-raw))<1e-13
        assert np.max(np.abs(checks-direct.sum(axis=4)))<1e-13
        n,k,y,f = 3,1,0,ix["a"]
        for near, target in (("a","a"),("q","q")):
            c,b = ix[near],ix[target]
            immediate = lam[0,c,f,b]/div[0,c,k,n,y,f]
            earlier = lam[1,c,f,b]/div[1,c,k,n,y,f]
            assert immediate>1. and immediate>earlier
    absent=dict(panels={"ALL":{"tests":{"IMMEDIATE_OVER_BASE":{"status":"UNASSESSABLE"}}}})
    assert verdict({"z":absent,"i":absent})=="UNASSESSABLE"


def verify_producer_receipt(out, freeze, expected_path):
    spelling.verify_producer_receipt(out, freeze, expected_path)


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
        assert all(v["panels"]["ALL"]["support"]["passes"] and v["panels"]["NOVEL"]["support"]["passes"]
                   for v in result["views"].values())
        assert all(any(r["changed"][2] for r in v["ledger"].values()) for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact finite prefix totals by typed width, first sign, final marker and familiarity",
                     "same conditional probability margins, distinct later sign lifts",
                     "consecutive prior slots, no first word donation, both full-volume phases"]))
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
