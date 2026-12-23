"""Compare documented and alternative fitted parses at identical visible word geometry."""
from collections import Counter, defaultdict
from fractions import Fraction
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
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2132 as parent

grouped, category = parent.grouped, parent.category

spelling = grouped.spelling
base, page, encode, markers = grouped.base, grouped.page, grouped.encode, grouped.markers
reference = grouped.reference
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
OUT = "results/E2135"
REG = "data/metadata/E2135_registration.json"
PROTOCOL = "experiments/E2135_MATCHED_PARSE_ALLOCATION_PROTOCOL.md"
CODE = "tools/E2135.py"
HARD_SECONDS = 240
MODELS = ("ALT", "CANON", "TYPED2", "CAL_CLOCK")
PANELS = category.PANELS
CONTRASTS = ((1, 0), (1, 3), (0, 3), (1, 2), (0, 2))
MIN_ALTERED = 100
MIN_GROUPS = 15


def choose_allocation(word, canonical, parts, prefixes, audit):
    """Select a same-width-multiset parse with minimal original cut overlap."""
    assert "".join(parts[x] for x in canonical) == word
    if len(canonical) <= 3:
        return canonical, 1
    start, end = len(parts[canonical[0]]), len(word) - len(parts[canonical[-1]])
    internal = canonical[1:-1]
    widths = Counter(len(parts[u]) for u in internal)
    sizes = tuple(sorted(widths))
    width_id = {n: i for i, n in enumerate(sizes)}
    available = tuple(widths[n] for n in sizes)
    old = set()
    offset = start
    for u in internal[:-1]:
        offset += len(parts[u])
        old.add(offset)
    assert len(old) == len(internal)-1 and max(old) < end

    def candidates(at, residual):
        for u in prefixes[word[at]]:
            w = parts[u]
            dest = at + len(w)
            i = width_id.get(len(w))
            if i is not None and residual[i] and dest <= end and word.startswith(w, at):
                left = residual[:i] + (residual[i]-1,) + residual[i+1:]
                yield u, dest, left

    if audit:
        @lru_cache(maxsize=None)
        def solve(at, residual):
            if at == end:
                assert not any(residual)
                return 1, (0, ())
            n = 0
            best = None
            for u, dest, remaining in candidates(at, residual):
                count, choice = solve(dest, remaining)
                n += count
                if count:
                    result = choice[0]+int(dest in old), (u,*choice[1])
                    best = result if best is None else min(best,result)
            return n, best
        count, choice = solve(start, available)
    else:
        values = [dict() for _ in range(end+1)]
        values[start][available] = (1, (0, ()))
        for at in range(start,end):
            for residual,(n,(cost,tape)) in values[at].items():
                for u,dest,remaining in candidates(at,residual):
                    token = cost + int(dest in old), (*tape,u)
                    previous, stash = values[dest].get(remaining,(0,token))
                    values[dest][remaining]=(previous+n,min(token,stash))
        count, choice = values[end][(0,)*len(sizes)]
    assert count >= 1 and choice is not None
    answer=(canonical[0],*choice[1],canonical[-1])
    assert ("".join(parts[u] for u in answer) == word and
            Counter(map(len,(parts[u] for u in answer))) == Counter(map(len,(parts[u] for u in canonical))))
    assert (answer != canonical) == (count > 1)
    assert (choice[0] < len(old)) == (count > 1)
    return answer, count


def prepare(rows, audit, budget):
    keys, parts, fallback = grouped.fragment_inventory(rows, grouped.ALPHABET)
    assert len(keys) <= 96 and all(set(p)<=set(grouped.ALPHABET) for p in parts)
    index = {u: i for i, u in enumerate(keys)}
    prefixes = {c:[i for i,p in enumerate(parts) if p.startswith(c)] for c in grouped.ALPHABET}
    by_role = defaultdict(list)
    by_group = defaultdict(Counter)
    digest = sha256()

    @lru_cache(maxsize=20000)
    def choose(word, path):
        return choose_allocation(word,path,parts,prefixes,audit)

    for j,r in enumerate(rows):
        if j%256 == 0:
            budget()
        canonical = tuple(index[u] for u in r["units"])
        different,n = choose(r["word"],canonical)
        by_role[r["role"]].append((canonical,different))
        by_group[r["group"]].update(words=1,altered=int(different!=canonical),other_paths=n-1)
        digest.update(encode([r["locus"],r["i"],canonical,different,n]))
    detail = {
        g:{k:c[k] for k in ("words","altered","other_paths")} for g,c in sorted(by_group.items())
    }
    changed=sum(c["altered"] for c in detail.values())
    changed_groups=sum(c["altered"]>0 for c in detail.values())
    receipt=dict(n=len(rows),altered=changed,altered_groups=changed_groups,
                 competing_occurrence_paths=sum(c["other_paths"] for c in detail.values()),
                 passes=changed>=MIN_ALTERED and changed_groups>=MIN_GROUPS,
                 per_group=detail,parse_hash=digest.hexdigest(),
                 inventory_hash=sha256(encode(list(zip(keys,parts,strict=True)))).hexdigest(),
                 literal_fallback=fallback)
    return (parts,prefixes,by_role),receipt


def paired_laws(pairs, parts, audit):
    original, alternative = zip(*pairs,strict=True)
    start, canonical = grouped.transitions(original,parts,audit)
    _, varied = grouped.transitions(alternative,parts,audit)
    n=len(start)
    base=canonical[1]
    changed=base.copy()
    emit=varied[1,:n,:,:n]
    cont=emit/emit.sum(axis=2,keepdims=True)
    changed[:n,:,:n]=(1.-base[:n,:,n,None])*cont
    assert np.array_equal(changed[:,:,n],base[:,:,n]) and np.array_equal(changed[n],base[n])
    assert np.max(np.abs(changed.sum(axis=2)-1.))<1e-12
    assert changed.min()>0.
    if original == alternative:
        assert np.max(np.abs(changed-base))<1e-12
    return start, np.stack((changed,base))


def fitted_laws(build, prepared, cap, audit, budget):
    typed, stock, typed_novel, typed_info = spelling.fitted_laws(build, cap, audit, budget)
    parts, prefixes, by_role = prepared
    all_widths, params = {}, {}
    for role in typed_info["widths"]:
        start, laws = paired_laws(by_role[role],parts,audit)
        all_widths[role] = [grouped.output_width(start, law, parts, cap, audit).tolist() for law in laws]
        params[role] = start, laws
        budget()

    @lru_cache(maxsize=20000)
    def raw_bits(word, role):
        raw, _ = grouped.surface(word, *params[role], parts, prefixes, audit)
        n = len(word)
        common = log2(typed_info["widths"][role][2][n])
        group_bits = tuple(common + log2(p / widths[n])
                           for p, widths in zip(raw, all_widths[role], strict=True))
        _, longer, clock = typed(word, role)
        assert max(*group_bits, longer, clock) <= common + 1e-9
        return (*group_bits, longer, clock)

    by_width = defaultdict(list)
    for word in sorted(stock):
        by_width[len(word)].append(word)
    assert max(by_width) <= cap
    known, common_novel = {}, {}
    for role, widths in typed_info["widths"].items():
        total = widths[2]
        cells = known[role] = [(0.,)*len(MODELS)]
        for n in range(1, cap + 1):
            strings = by_width[n]
            rows = [raw_bits(word, role) for word in strings]
            if audit:
                seen = [fsum(2.**r[i] for r in rows) / total[n] for i in range(len(MODELS))]
            else:
                width_log = log2(total[n])
                seen = [fsum(2.**(r[i] - width_log) for r in rows) for i in range(len(MODELS))]
            cells.append(category.category_fractions(seen, len(grouped.ALPHABET)**n, len(strings)))
        new = 1. - fsum(p[-1]*w for p, w in zip(cells, total, strict=True))
        assert 0. < new < 1. and abs(new - typed_novel[role][2]) < 1e-10
        common_novel[role] = new
        budget()

    @lru_cache(maxsize=20000)
    def predict(word, role):
        raw = raw_bits(word, role)
        n = len(word)
        unfamiliar = word not in stock
        width_log = log2(typed_info["widths"][role][2][n])
        scores, move = parent.equalize(raw, known[role][n], unfamiliar, width_log)
        return scores, int(unfamiliar), raw[1] - raw[0], move

    meta = dict(group_widths=all_widths, common_widths={r:w[2] for r,w in typed_info["widths"].items()},
                known_fraction=known, common_novel=common_novel,
                stock_hash=sha256(encode(sorted(stock))).hexdigest(),
                stock_sizes={str(n):len(by_width[n]) for n in range(1,cap+1)})
    return predict, common_novel, meta


def assess(book, panel, seed, audit):
    def keep(row):
        if panel == "novel":
            return row[1] == 1
        if panel == "familiar":
            return row[1] == 0
        return panel != "repeats" or row[4] is not None

    data = {g: [r for r in rows if keep(r)] for g, rows in book.items()}
    data = {g: rows for g, rows in data.items() if rows}
    slots, groups = sum(map(len, data.values())), len(data)
    s, g = PANELS[panel]
    ok = slots >= s and groups >= g
    if panel == "novelty":
        keys = [("COMMON", lambda row: row[1] - row[3])]
        margin = Fraction(5, 100)
    elif panel == "repeats":
        keys = [(m, lambda row, i=i: row[4] - row[5][i]) for i, m in enumerate(MODELS)]
        margin = Fraction(5, 1000)
    else:
        keys = [(MODELS[i] + "_OVER_" + MODELS[j], lambda row, i=i, j=j: row[2][i] - row[2][j])
                for i, j in CONTRASTS]
        keys += [("RAW_CANON_OVER_ALT", lambda row: row[6]),
                 ("ALLOCATION_CANON_OVER_ALT", lambda row: row[7])]
        margin = reference.MARGIN
    tests = {}
    for i, (m, metric) in enumerate(keys):
        tests[m] = dict(status="UNASSESSABLE")
        if ok:
            sums = {}
            for g, rows in data.items():
                delta = Fraction(str(fsum(map(metric, rows)))) / len(rows)
                sums[g] = [delta - reference.EPS, delta + reference.EPS]
            tests[m] = spelling.estimate(sums, seed + i, audit, margin)
    return dict(support=dict(slots=slots, groups=groups, passes=ok), tests=tests)


def verdict(views):
    if any(not fit["allocation"]["passes"] for view in views.values() for fit in view["fits"].values()):
        return "UNASSESSABLE_REASSIGNMENT_SUPPORT"
    tests = [v["panels"][p]["tests"] for v in views.values() for p in ("full","novel")]

    def statuses(key):
        return [t[key]["status"] for t in tests]

    primary=statuses("CANON_OVER_ALT")
    positive=["POSITIVE"]*4
    if "UNASSESSABLE" in primary:
        return "UNASSESSABLE"
    canonical=statuses("CANON_OVER_CAL_CLOCK")==positive
    alternative=statuses("ALT_OVER_CAL_CLOCK")==positive
    if primary==positive and canonical:
        return "DOCUMENTED_ALLOCATION_ADVANTAGE"
    if primary==["NEGATIVE"]*4 and alternative:
        return "ALTERNATIVE_ALLOCATION_ADVANTAGE"
    if primary==["EQUIVALENT"]*4 and canonical and alternative:
        return "ALTERNATIVE_ALLOCATION_SUFFICIENT"
    return "OPEN_OR_MIXED"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    originals = grouped.input_rows(raw,entries,audit,budget)
    for_view, views = {}, {}
    for vi,view in enumerate(VIEWS):
        rows=originals[view]
        assert len(rows)==(5000,12676)[vi]
        cap=max(len(r["word"]) for r in rows)
        groups={r["group"] for r in rows}
        fits, plans = {}, {}
        for fold in range(5):
            build=[r for r in rows if r["fold"]!=fold]
            fitting={r["group"] for r in build}
            held={g for g in groups if folds[g]==fold}
            assert not fitting&held and fitting|held==groups
            matrix, detail=prepare(build,audit,budget)
            plans[fold]=(build,matrix)
            fits[str(fold)]=dict(train=sorted(fitting),held=sorted(held),train_slots=len(build),allocation=detail)
            checkpoint(dict(stage="FITTING_ALLOCATION_CHECKED",view=view,fold=fold,
                            changed=detail["altered"],groups=detail["altered_groups"],passes=detail["passes"]))
        for_view[view]=plans
        views[view]=dict(slots=len(rows),max_width=cap,fits=fits,panels={},ledger={})

    if all(fit["allocation"]["passes"] for r in views.values() for fit in r["fits"].values()):
        for vi,view in enumerate(VIEWS):
            material=views[view]
            fitted={}
            for fold,(build,matrix) in for_view[view].items():
                fitted[fold]=fitted_laws(build,matrix,material["max_width"],audit,budget)
                material["fits"][str(fold)]["fit"]=fitted[fold][-1]
                checkpoint(dict(stage="FIT_COMPLETE",view=view,fold=fold))
            book=category.score_rows(originals[view],fitted,budget)
            material["ledger"]=book
            material["panels"]={p:assess(book,p,2135000+1000*vi+100*i,audit)
                                for i,p in enumerate(PANELS)}
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    parent.qualify()
    pieces=("a","b","e","ee","eee","q","y")
    prefixes={c:[i for i,p in enumerate(pieces) if p.startswith(c)] for c in "abeqy"}
    examples=(("qeeey",(5,2,3,6)),("qeeeeey",(5,2,3,3,6)),("qabey",(5,0,1,2,6)),
              ("qeeeeeey",(5,2,3,4,6)),("qeeey",(5,4,6)))

    def enumerate_paths(tape):
        if not tape:
            yield ()
        for i,p in enumerate(pieces):
            if tape.startswith(p):
                for rest in enumerate_paths(tape[len(p):]):
                    yield (i,*rest)

    def boundaries(tape):
        return {sum(len(pieces[i]) for i in tape[:j]) for j in range(1,len(tape))}

    for word,original in examples:
        widths=Counter(len(pieces[i]) for i in original)
        paths=[t for t in enumerate_paths(word) if t[0]==original[0] and t[-1]==original[-1] and
               Counter(len(pieces[i]) for i in t)==widths]
        best=min(paths,key=lambda t:(len(boundaries(t)&boundaries(original)),t))
        for audit in (False,True):
            assert choose_allocation(word,original,pieces,prefixes,audit)==(best,len(paths))
    sample=[((5,2,3,6),(5,3,2,6))]*40 + [((0,1),(0,1)),((5,),(5,))]
    _,laws=paired_laws(sample,pieces,False)
    assert np.max(np.abs(laws[1]-laws[0]))>.2
    assert np.array_equal(laws[0][:,:,-1],laws[1][:,:,-1])
    rows=[dict(word="qeeey",units=("q","e","E","y"),parts=("q","e","ee","y"),
               role="INTERIOR",group="f101",locus="f101r.2",i=i) for i in range(40)]
    _, status=prepare(rows,True,lambda:None)
    assert not status["passes"] and status["altered"]==40 and status["altered_groups"]==1
    assert verdict({"owned":dict(fits={"0":dict(allocation=status)})})=="UNASSESSABLE_REASSIGNMENT_SUPPORT"


def owned_records():
    literals=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in grouped.owned_records():
        words=list(row["tokens"])
        units=list(row["units"])
        spans=list(row["spans"])
        off=int(row["locus_id"].rsplit(".",1)[1])
        for i in range(1,len(words)):
            if (i+off)%4:
                continue
            word=("qeeey","deeer","reeed","leeea")[(i+off//2)%4]
            atoms=[(0,1,literals[word[0]]),(1,2,literals["e"]),(2,4,"Z3"),(4,5,literals[word[-1]])]
            words[i]=word
            units[i]=[u for _,_,u in atoms]
            spans[i]=[dict(start=a,end=b,code=u,rule_line=1) for a,b,u in atoms]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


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
            for r, split, folds in owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert len(result["views"])==2
        for view in result["views"].values():
            assert view["panels"] and all(p["support"]["passes"] for p in view["panels"].values())
            assert all(f["allocation"]["passes"] for f in view["fits"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exhaustive exact parse count and cut-overlap tie order",
                     "shared edges, continuation direction and same-width-multiset proofs",
                     "support failure stops before outcomes and full owned qualification",
                     "unchanged original complete-width and familiarity budget"]))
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
