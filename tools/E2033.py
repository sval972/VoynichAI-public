'''Test replacement-only recurrence where both witnesses record the same lines.'''
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2013 as agreement, E2031 as replacement

spans, bridge, base, page, encode = (replacement.spans, replacement.bridge, replacement.base,
                                   replacement.page, replacement.encode)
ref, markers, roles = replacement.ref, replacement.markers, replacement.roles
SOURCE, VIEWS, Q, MAPS = replacement.SOURCE, replacement.VIEWS, replacement.Q, replacement.MAPS
AREA = Q * Q
OUT = "results/E2033"
REG = "data/metadata/E2033_registration.json"
PROTOCOL = "experiments/E2033_MATCHED_REPLACEMENT_PROTOCOL.md"
CODE = "tools/E2033.py"
HARD_SECONDS = 840
SCOPES = ("FULL", "COMMON")
FULL_ANCHORS = (((30633, 30, 99, 3725, 699), (30633, 30, 99, 3725, 1043)),
                ((220169, 42, 150, 11085, 4712), (220169, 42, 150, 11085, 6694)))


def inventory(rows, audit):
    lines = defaultdict(list)
    for row in rows:
        lines[row.line].append(row.word)
    pairs, exact = agreement.matched.pair_counts(lines, audit)
    return [pairs, exact.total(), len(rows), len(lines)]


def summarize(ledger, label, seed, audit):
    panels = {scope: replacement.grade(ledger, scope, label, seed+i, audit)
              for i, scope in enumerate(SCOPES)}
    full, common = (panels[k]["groups"] for k in SCOPES)
    assert common.keys() <= full.keys()
    gates = {name: replacement.support(panels[name]["groups"][g] for g in common)
             for name in SCOPES}
    paired = dict(support=gates, decision="UNASSESSABLE")
    if all(g["passes"] for g in gates.values()):
        changes = {g: [replacement.rate(common[g]) - replacement.rate(full[g])] * 2
                   for g in sorted(common)}
        e = roles.statistic(changes, seed+2, audit, 1)
        paired.update(effect=e, decision=replacement.decision(e))
    return dict(scopes=panels, common_minus_full=paired)


def outcome(statuses):
    if "UNASSESSABLE" in statuses:
        return "UNASSESSABLE"
    if all(s == "POSITIVE" for s in statuses):
        return "COMMON_EXCESS"
    if all(s in ("NEGATIVE", "EQUIVALENT") for s in statuses):
        return "NO_COMMON_POSITIVE"
    return "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    books, fold_of = agreement.matched.view_pages(entries)
    tables = {v: {} for v in VIEWS}
    metadata = {v: {} for v in VIEWS}
    alignment = {}
    mappings = {}
    for v in VIEWS:
        canonical, inverse = {}, {}
        for row in entries[v].values():
            bridge.remember(zip(row["tokens"], row["units"], strict=True), canonical, inverse)
        typed = {w: tuple(w) for w in canonical}
        alphabet = {code: chr(0xe000+i)
                    for i, code in enumerate(sorted({c for w in canonical.values() for c in w}))}
        mappings[v] = typed, canonical, alphabet

    for fold in sorted(set(fold_of.values())):
        fits, graphs = {}, {}
        for v in VIEWS:
            forms, canonical, alphabet = mappings[v]
            fits[v] = ref.hidden.WidthFit([r for group, book in books[v].items() if fold_of[group] != fold
                                          for lines in book.values() for loc, words in lines.items()
                                          for r in ref.half.span(loc, words)])
            words = sorted(fits[v].familiar)
            old, fig = bridge.graph_pair(words, canonical, alphabet, audit)
            graphs[v] = {m: spans.new_graph(old[m], words, units, audit, budget)
                         for m, units in zip(MAPS, (forms, canonical), strict=True)}
            metadata[v][str(fold)] = fig | dict(
                replacement_edges={m: len(g.edges[-1]) for m, g in graphs[v].items()})
        checkpoint(dict(stage="ORIGINAL_FOLD_LAWS", fold=fold,
                        types={v: len(fits[v].familiar) for v in VIEWS}))
        for group in sorted(g for g, f in fold_of.items() if f == fold):
            original = {v: books[v].get(group, {}) for v in VIEWS}
            alignment[group] = {}
            for v in VIEWS:
                tables[v][group] = {}
            for p in sorted(set().union(*(b.keys() for b in original.values()))):
                frames = {v: agreement.matched.describe(original[v].get(p), audit)[0] for v in VIEWS}
                joint = [agreement.shared_familiar(frames[VIEWS[0]][i], frames[VIEWS[1]][i],
                          fits[VIEWS[0]], fits[VIEWS[1]], audit) for i in (0, 1)
                         ] if all(frames.values()) else [[], []]
                alignment[group][p] = [inventory(rows, audit) for rows in joint]
                p_views = {}
                for v in VIEWS:
                    if not frames[v]:
                        continue
                    own = [replacement.admit(side, fits[v], False) for side in frames[v]]
                    p_views[v] = tables[v][group][p] = dict(parts=[])
                    for i in (0, 1):
                        full = replacement.observe(own[i], own[1-i], fits[v], graphs[v], audit, budget, False)
                        common = (full if own == joint else
                            replacement.observe(joint[i], joint[1-i], fits[v], graphs[v], audit, budget, False))
                        assert common["pairs"] <= full["pairs"] and common["words"] <= full["words"]
                        assert common["donors"] <= full["donors"]
                        p_views[v]["parts"].append(dict(FULL=full, COMMON=common))
                if len(p_views) == 2:
                    a, b = (p_views[v]["parts"] for v in VIEWS)
                    for u, w in zip(a, b, strict=True):
                        x, y = u["COMMON"], w["COMMON"]
                        assert (x["roster_sha"], x["pairs"]) == (y["roster_sha"], y["pairs"])
                        if x["pairs"]:
                            assert [c["counts"] for c in x["forms"]["TYPED"]["cells"]] == [
                                    c["counts"] for c in y["forms"]["TYPED"]["cells"]]
            checkpoint(dict(stage="GROUP_COMPLETE", group=group, fold=fold, pages=len(alignment[group])))

    all_role = [sum(part[i] for b in alignment.values() for p in b.values() for part in p)
                for i in range(4)]
    views = {}
    for v_i, v in enumerate(VIEWS):
        panels = {m: summarize(tables[v], m, 2033000+100*v_i+10*i, audit) for i, m in enumerate(MAPS)}
        if not owned:
            def anchor(name, mapping):
                support = panels[mapping]["scopes"][name]["support"]
                return tuple(support[k] for k in ("pairs", "groups", "parts", "words", "events"))
            assert tuple(anchor("FULL", m) for m in MAPS) == FULL_ANCHORS[v_i]
            assert all(anchor("COMMON", m)[:2] == (12793, 28) for m in MAPS)
            assert tuple(all_role) == agreement.ANCHOR
        views[v] = dict(ledger=tables[v], panels=panels, fits=metadata[v],
                        map_sha=sha256(encode(sorted(mappings[v][1].items()))).hexdigest())
    statuses = [p["scopes"]["COMMON"]["decision"] for v in views.values() for p in v["panels"].values()]
    return dict(outcome=outcome(statuses), views=views, all_role=all_role, alignment=alignment,
                source_policy_counts=policy, quanta=Q, protected_access=False)


def qualify():
    def rows(line, words):
        return list(ref.half.span(line, words))

    a = rows("owned.1", ["ay", "cby", "dn"]) + rows("owned.3", ["ebn", "abf", "af"])
    b = rows("owned.1", ["ay", "cby", "zz"]) + rows("owned.3", ["ebn", "abf", "af"])
    known = SimpleNamespace(familiar={"ay", "cby", "ebn", "af"})
    other = SimpleNamespace(familiar={"ay", "cby", "af"})
    words = ["ay", "cby", "aay", "dn", "ebn"]
    typed = {w: tuple(w) for w in words}
    canonical = typed | {"cby": ("c", "by")}
    for audit in (False, True):
        assert agreement.shared_familiar(a, b, known, other, audit) == [a[-1]]
        assert agreement.shared_familiar(a, a, known, other, audit) == [a[0], a[1], a[-1]]
        original, _ = bridge.graph_pair(words, canonical,
            {c: chr(0xe000+i) for i, c in enumerate(sorted({x for w in canonical.values() for x in w}))}, audit)
        graphs = {m: spans.new_graph(original[m], words, units, audit, lambda: None)
                  for m, units in zip(MAPS, (typed, canonical), strict=True)}
        assert set(graphs["TYPED"].edges[-1]) == {("ay", "cby"), ("dn", "ebn")}
        assert set(graphs["CANONICAL"].edges[-1]) == {("dn", "ebn")}
        assert frozenset(("aay", "ay")) in set(map(frozenset, graphs["TYPED"].edges[1]))
        sample = rows("toy.1", ["ay", "dn", "ay"]) + rows("toy.3", ["ebn", "cby", "cby"])
        assert sum(c[-1] for c in spans.cross_counts(sample, graphs["TYPED"], audit).values()) == 4
        assert sum(c[-1] for c in spans.cross_counts(sample, graphs["CANONICAL"], audit).values()) == 1
        empty = summarize({}, "TYPED", 2033000, audit)
        assert empty["scopes"]["COMMON"]["decision"] == "UNASSESSABLE"
        assert empty["common_minus_full"]["decision"] == "UNASSESSABLE"
    assert outcome(["POSITIVE"] * 4) == "COMMON_EXCESS"
    assert outcome(["EQUIVALENT", "NEGATIVE"] * 2) == "NO_COMMON_POSITIVE"
    assert outcome(["POSITIVE", "EQUIVALENT"] * 2) == "OPEN"


def fixture():
    for row, split, folds in agreement.fixture():
        number = int(row["locus_id"].rsplit(".", 1)[1])
        words, units, spans_ = (row[k].copy() for k in ("tokens", "units", "spans"))
        # Planted neighbors in different roles and different lines of the same parity.
        if number % 4 < 2:
            graft = {0: "cby", 1: "cby", 6: "ebn"}
        else:
            graft = {0: "ay", 1: "dn", 6: "ay"}
        for i, word in graft.items():
            words[i] = word
            units[i] = ["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in word]
            spans_[i] = [dict(start=j, end=j+1, code=u, rule_line=1) for j, u in enumerate(units[i])]
        yield row | dict(tokens=words, units=units, spans=spans_), split, folds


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
                path=path, sha256=digest, role="DERIVED_E008_TRAIN_ONLY"))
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
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt=run_once(p,base.sha(p),split,folds,out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["outcome"] == "COMMON_EXCESS"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["whole-line agreement before filtering","typed and canonical site oracle",
                                "exact refusal and decision paths","both full invented phases"]))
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
        assert base.load(f"{OUT}/producer_complete.json")["freeze"] == freeze
        assert not (ROOT / OUT / "producer_original_failure.json").exists()
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
