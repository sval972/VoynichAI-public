"""Compare documented fragments with a width-matched dictionary of common substrings."""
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
OUT = "results/E2136"
REG = "data/metadata/E2136_registration.json"
PROTOCOL = "experiments/E2136_WIDTH_MATCHED_DICTIONARY_PROTOCOL.md"
CODE = "tools/E2136.py"
HARD_SECONDS = 240
MODELS = ("FREQ_MIN", "DOC_MIN", "DOC_CANON", "TYPED2", "CAL_CLOCK")
PANELS = category.PANELS
CONTRASTS = ((1, 0), (1, 4), (0, 4), (2, 1), (2, 3), (1, 3), (0, 3))
MIN_REPLACED = 5


def frequency_dictionary(words, documented, audit):
    sizes = Counter(len(s) for s in documented if len(s) >= 2)
    tokens = Counter(words) if audit else ((w,1) for w in words)
    by_length = {n:Counter() for n in sizes}
    for word, weight in (tokens.items() if audit else tokens):
        for n, counts in by_length.items():
            for start in range(len(word)-n+1):
                counts[word[start:start+n]] += weight
    selected = {s for s in documented if len(s)==1}
    for n,k in sizes.items():
        counts = by_length[n]
        assert all(s in counts for s in documented if len(s)==n)
        best = sorted(counts,key=lambda s:(-counts[s],s))[:k]
        assert len(best)==k
        selected.update(best)
    result=tuple(sorted(selected))
    assert Counter(map(len,result))==Counter(map(len,documented))
    return result


def prefix_index(parts, alphabet):
    return {c:[i for i,p in enumerate(parts) if p.startswith(c)] for c in alphabet}


def shortest(word, parts, prefixes, audit):
    if audit:
        @lru_cache(maxsize=None)
        def suffix(at):
            if at==len(word):
                return ()
            paths=((i,*suffix(at+len(parts[i]))) for i in prefixes[word[at]]
                    if word.startswith(parts[i],at))
            return min(paths,key=lambda seq:(len(seq),seq))
        best=suffix(0)
    else:
        shortest_at=[()] + [None]*len(word)
        for at,c in enumerate(word):
            previous=shortest_at[at]
            assert previous is not None
            for i in prefixes[c]:
                if word.startswith(parts[i],at):
                    end=at+len(parts[i])
                    candidate=(*previous,i)
                    existing=shortest_at[end]
                    if existing is None or (len(candidate),candidate)<(len(existing),existing):
                        shortest_at[end]=candidate
        best=shortest_at[-1]
    assert "".join(parts[i] for i in best)==word
    return best


def prepare(rows, audit, budget):
    _, documented, fallback = grouped.fragment_inventory(rows,grouped.ALPHABET)
    doc=tuple(sorted(documented))
    freq=frequency_dictionary([r["word"] for r in rows],doc,audit)
    assert len(doc)==len(freq)<=96
    shared=sorted(set(doc)&set(freq))
    profile=Counter(map(len,doc))
    assert profile==Counter(map(len,freq))
    replaced=len(doc)-len(shared)
    evidence=dict(stock_types=len({r["word"] for r in rows}),parts_by_width=dict(profile),
                  shared_by_width=dict(Counter(map(len,shared))), replaced=replaced,
                  document_hash=sha256(encode(doc)).hexdigest(),frequency_hash=sha256(encode(freq)).hexdigest(),
                  literal_fallback=fallback,passes=replaced>=MIN_REPLACED)
    budget()
    return (freq,doc),evidence


def fit_parses(rows, dictionaries, audit, budget):
    freq,doc=dictionaries
    freq_index,doc_index=(prefix_index(s,grouped.ALPHABET) for s in dictionaries)
    canonical={w:i for i,w in enumerate(doc)}
    grouped_rows=defaultdict(lambda:[[],[],[]])
    lengths=Counter()
    dig=sha256()

    @lru_cache(maxsize=20000)
    def splits(w):
        return shortest(w,freq,freq_index,audit), shortest(w,doc,doc_index,audit)
    for i,r in enumerate(rows):
        if i%256==0:
            budget()
        word=r["word"]
        data=grouped_rows[r["role"]]
        a,b=splits(word)
        c=tuple(canonical[x] for x in r["parts"])
        assert len(b)<=len(c)
        for lane,seq in zip(data,(a,b,c),strict=True):
            lane.append(seq)
        lengths.update(freq_min=len(a),doc_min=len(b),doc_canon=len(c),
                       changed_doc=int(b!=c),equal_min_count=int(len(a)==len(b)),words=1)
        dig.update(encode([r["locus"],r["i"],a,b,c]))
    return grouped_rows,(freq_index,doc_index,doc_index),dict(lengths=dict(lengths),fit_parse_hash=dig.hexdigest())


def fitted_laws(build, prepared, cap, audit, budget):
    typed, stock, typed_novel, typed_info = spelling.fitted_laws(build, cap, audit, budget)
    seqs, prefixes, parse_info=fit_parses(build,prepared,audit,budget)
    parts=(*prepared,prepared[1])
    all_widths, params={}, {}
    for role in typed_info["widths"]:
        lanes=seqs[role]
        widths, fits=[], []
        for paths, atoms in zip(lanes,parts,strict=True):
            start, law=grouped.transitions(paths,atoms,audit)
            widths.append(grouped.output_width(start,law[1],atoms,cap,audit).tolist())
            fits.append((start,np.stack((law[1],law[1]))))
        all_widths[role]=widths
        params[role]=fits
        budget()

    @lru_cache(maxsize=20000)
    def raw_bits(word, role):
        raw=[]
        for (start,law),atoms,index in zip(params[role],parts,prefixes,strict=True):
            (m,check),_=grouped.surface(word,start,law,atoms,index,audit)
            assert m==check
            raw.append(m)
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
                stock_hash=sha256(encode(sorted(stock))).hexdigest(), parsing=parse_info,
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
        keys += [("RAW_DOC_OVER_FREQ", lambda row: row[6]),
                 ("ALLOCATION_DOC_OVER_FREQ", lambda row: row[7])]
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
    if any(not fit["dictionary"]["passes"] for view in views.values() for fit in view["fits"].values()):
        return "UNASSESSABLE_DICTIONARY_SEPARATION"
    tests = [v["panels"][p]["tests"] for v in views.values() for p in ("full","novel")]

    def statuses(key):
        return [t[key]["status"] for t in tests]

    primary=statuses("DOC_MIN_OVER_FREQ_MIN")
    positive=["POSITIVE"]*4
    if "UNASSESSABLE" in primary:
        return "UNASSESSABLE"
    documented=statuses("DOC_MIN_OVER_CAL_CLOCK")==positive
    frequency=statuses("FREQ_MIN_OVER_CAL_CLOCK")==positive
    if primary==positive and documented:
        return "DOCUMENTED_DICTIONARY_ADVANTAGE"
    if primary==["NEGATIVE"]*4 and frequency:
        return "FREQUENCY_DICTIONARY_ADVANTAGE"
    if primary==["EQUIVALENT"]*4 and documented and frequency:
        return "FREQUENCY_DICTIONARY_SUFFICIENT"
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
            fits[str(fold)]=dict(train=sorted(fitting),held=sorted(held),train_slots=len(build),dictionary=detail)
            checkpoint(dict(stage="FITTING_DICTIONARY_CHECKED",view=view,fold=fold,
                            replaced=detail["replaced"],passes=detail["passes"]))
        for_view[view]=plans
        views[view]=dict(slots=len(rows),max_width=cap,fits=fits,panels={},ledger={})

    if all(fit["dictionary"]["passes"] for r in views.values() for fit in r["fits"].values()):
        for vi,view in enumerate(VIEWS):
            material=views[view]
            fitted={}
            for fold,(build,matrix) in for_view[view].items():
                fitted[fold]=fitted_laws(build,matrix,material["max_width"],audit,budget)
                material["fits"][str(fold)]["fit"]=fitted[fold][-1]
                checkpoint(dict(stage="FIT_COMPLETE",view=view,fold=fold))
            book=category.score_rows(originals[view],fitted,budget)
            material["ledger"]=book
            material["panels"]={p:assess(book,p,2136000+1000*vi+100*i,audit)
                                for i,p in enumerate(PANELS)}
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    parent.qualify()
    from itertools import product
    parts=("a","ab","b","bc","c")
    starts=prefix_index(parts,"abc")
    words=["abca","bcab","abca","abab","cabca","aa"]

    def enumerate_paths(word):
        if not word:
            yield ()
        for i,piece in enumerate(parts):
            if word.startswith(piece):
                for rest in enumerate_paths(word[len(piece):]):
                    yield (i,*rest)

    for audit in (False,True):
        for width in range(1,7):
            for tape in map("".join,product("abc",repeat=width)):
                expected=min(enumerate_paths(tape),key=lambda row:(len(row),row))
                assert shortest(tape,parts,starts,audit)==expected
    doc=("a","ab","aa","b","bc","c")
    counts={p:sum(w.startswith(p,j) for w in words for j in range(len(w)-1))
            for p in map("".join,product("abc",repeat=2))}
    target=tuple(sorted(["a","b","c",*sorted(counts,key=lambda p:(-counts[p],p))[:3]]))
    assert target==("a","ab","b","bc","c","ca")
    assert frequency_dictionary(words,doc,False)==frequency_dictionary(words,doc,True)==target
    no=dict(fits={"0":dict(dictionary=dict(passes=False))})
    assert verdict({"invented":no})=="UNASSESSABLE_DICTIONARY_SEPARATION"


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
        assert len(result["views"])==2
        for view in result["views"].values():
            assert view["panels"] and all(p["support"]["passes"] for p in view["panels"].values())
            assert all(f["dictionary"]["passes"] for f in view["fits"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["type and occurrence substring counts at equal width budgets",
                     "minimum parse and exact lexical ties; readiness stops before outcomes",
                     "both full invented phases, original category-budget replay"]))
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
