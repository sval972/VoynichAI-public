"""Test minimum fragment cover under paired uncertain-spacing readings."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2119 as cuts, E2121 as fragments, E2122 as tail

fixed, grouped = cuts.fixed, cuts.grouped
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
OUT = "results/E2124"
REG = "data/metadata/E2124_registration.json"
PROTOCOL = "experiments/E2124_UNCERTAIN_SPACING_FRAGMENT_CONSTRAINT_PROTOCOL.md"
CODE = "tools/E2124.py"
ALPHABET = fixed.typed.ALPHABET
POLICIES = ("strict-v1", "uncertain-split-v1", "uncertain-join-v1")
MIN_LINES, MIN_GROUPS = 300, 20


def offsets(words):
    positions = [0]
    for word in words:
        positions.append(positions[-1] + len(word))
    return positions


def fit(rows, audit):
    inside = [r for r in rows if r["role"] == "INTERIOR"]
    _, found, _ = grouped.fragment_inventory(inside, ALPHABET)
    pieces = set(found) | set(ALPHABET)
    assert all(not set(piece) - set(ALPHABET) for piece in pieces)
    forward = fragments.buckets(pieces)
    reverse = fragments.buckets(piece[::-1] for piece in pieces)
    if audit:
        by_last, reverse_by_last = defaultdict(list), defaultdict(list)
        for piece in sorted(pieces):
            by_last[piece[-1]].append(piece)
            reverse_by_last[piece[0]].append(piece[::-1])
        cover = lambda tape: tail.reverse_levels(tape, by_last)
        backwards = lambda tape: tail.reverse_levels(tape[::-1], reverse_by_last)
    else:
        cover = lambda tape: fragments.assemble(tape, forward)
        backwards = lambda tape: fragments.assemble(tape[::-1], reverse)
    evidence = dict(interior_training_words=len(inside), fragments=len(pieces),
                    multi_sign=sum(len(p)>1 for p in pieces),
                    fragment_sha256=sha256(encode(sorted(pieces))).hexdigest())
    return (forward, cover, backwards), evidence


def segment(tape, optional, model, audit):
    """Find individually forbidden optional cuts and their maximum joint retention."""
    dictionary, cover, backwards = model
    n = len(tape)
    p, r = cover(tape), backwards(tape)
    shortest = p[-1]
    assert shortest == r[-1] > 0
    missing = [k for k in sorted(optional) if p[k] + r[n-k] > shortest]
    if audit:
        best = [-n] * (n+1)
        best[0] = 0
        for start, sign in enumerate(tape):
            for piece in dictionary[sign]:
                end = start+len(piece)
                if tape.startswith(piece,start) and p[start]+1+r[n-end]==shortest:
                    best[end] = max(best[end],best[start]+int(end in optional))
        maximum = best[-1]
    else:
        best = [(0,0)] + [(n+1,0)] * n
        for start, sign in enumerate(tape):
            k,hits = best[start]
            for piece in dictionary[sign]:
                end = start+len(piece)
                if tape.startswith(piece,start):
                    best[end] = min(best[end],(k+1,hits-int(end in optional)))
        total, negative_hits = best[-1]
        assert total == shortest
        maximum = -negative_hits
    assert 0 <= maximum <= len(optional)-len(missing)
    return shortest, missing, maximum


def line_result(tape, shared, additional, model, audit):
    _, cover, _ = model
    n = len(tape)
    assert shared[0] == 0 and shared[-1] == n and not set(shared)&set(additional)
    goal = cover(tape)[-1]
    common = split = largest = 0
    impossible = []
    reference_segments = []
    observed = set(additional)
    for a,b in zip(shared,shared[1:]):
        selected = {c-a for c in additional if a<c<b}
        need, omitted, best = segment(tape[a:b],selected,model,audit)
        common += need
        largest += best
        impossible.extend(a+x for x in omitted)
        forced = (a,*sorted(a+x for x in selected),b)
        split += sum(cover(tape[x:y])[-1] for x,y in zip(forced,forced[1:]))
        reference_segments.extend(a+x for x in selected)
    assert observed == set(reference_segments) and common >= goal and split >= common
    assert set(impossible) <= observed
    assert (split == common) == (largest == len(additional))
    return dict(full_min=goal, common_extra=common-goal, split_extra=split-goal,
                individually_forbidden=impossible if common==goal else [],
                minimum_removed=len(additional)-largest if common==goal else None)


def alternatives(raw, split, folds, budget):
    roles = {v:{p:{} for p in POLICIES} for v in VIEWS}
    allowed = set(ALPHABET)
    for line in raw.splitlines():
        if not line.strip():
            continue
        raw_row = json.loads(line)
        v, policy = raw_row["view"].split("|",1)
        assert v == raw_row["source"]
        g, loc, fold = (raw_row[k] for k in ("folio_group","locus_id","fold"))
        page = loc.rsplit(".",1)[0]
        assert raw_row["split"] == split[g]["split"] == "train" and fold == folds[g]
        assert page in split[g]["pages"]
        source = (raw_row["source_sha256"],raw_row["alphabet"],raw_row["source_line_start"],raw_row["source_line_end"])
        assert source[2] > 0 and source[2] <= source[3]
        by_locus = roles[v+"_EVA"][policy]
        assert loc not in by_locus
        words = raw_row["tokens"]
        assert len(words) >= 3 and all(type(w) is str and w and not set(w)-allowed for w in words)
        by_locus[loc] = (g,page,fold,source,tuple(words))
        budget()
    return roles


def group_result(queries, model, audit, budget):
    counts = Counter()
    ledger = []
    for locus, join, split in queries:
        budget()
        merged, apart = join[-1], split[-1]
        tape = "".join(merged)
        assert tape == "".join(apart)
        shared, separate = offsets(merged), offsets(apart)
        added = sorted(set(separate)-set(shared))
        assert added and set(shared) < set(separate)
        r = line_result(tape,shared,added,model,audit)
        counts.update(lines=1, optional_sites=len(added), ordinary_cuts=len(shared)-2,
                      first_boundary_changed=int(shared[1]!=separate[1]))
        common_error = bool(r["common_extra"])
        counts["incompatible_common_lines"] += int(common_error)
        counts["incompatible_full_split_lines"] += int(bool(r["split_extra"]))
        if common_error:
            counts["optional_sites_without_common_cover"] += len(added)
        else:
            counts["admitted_optional_sites"] += len(added)
            count = len(r["individually_forbidden"])
            required = r["minimum_removed"]
            counts["individually_forbidden"] += count
            counts["minimum_removed"] += required
            counts["optional_joint_only_lines"] += int(required > 0 and count == 0)
            counts["lines_with_any_optional_conflict"] += int(required > 0)
            counts["additional_joint_removals"] += required-count
        ledger.append(dict(locus=locus, page=join[1], fold=join[2],
                           tape_sha256=sha256(tape.encode()).hexdigest(), length=len(tape),
                           ordinary=shared[1:-1], optional=added, **r))
    fields=("lines","optional_sites","ordinary_cuts","first_boundary_changed","incompatible_common_lines",
            "incompatible_full_split_lines","optional_sites_without_common_cover","admitted_optional_sites",
            "individually_forbidden","minimum_removed","optional_joint_only_lines",
            "lines_with_any_optional_conflict","additional_joint_removals")
    assert counts["optional_sites"]==counts["admitted_optional_sites"]+counts["optional_sites_without_common_cover"]
    return dict(census={f:counts[f] for f in fields}, rows=ledger)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    strict, old_census = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    strict_rows = grouped.input_rows(raw,strict,audit,budget)
    sources = alternatives(raw,split,folds,budget)
    correspondence = {}
    changed = defaultdict(list)
    for view in VIEWS:
        item = sources[view]
        base_rows, separate, merged = [item[p] for p in POLICIES]
        assert set(base_rows)==set(strict[view])
        assert all(len(item[p])==old_census[view[:2]+"|"+p] for p in POLICIES)
        both = set(separate)&set(merged)
        unmatched_separate = sorted(set(separate)-both)
        unmatched_merged = sorted(set(merged)-both)
        bad = []
        identical = 0
        for locus in sorted(both):
            a,b = merged[locus],separate[locus]
            if a[:4]!=b[:4] or "".join(a[-1])!="".join(b[-1]):
                bad.append([locus,"identity_or_tape"])
            elif a[-1]==b[-1]:
                identical += 1
            elif not set(offsets(a[-1])) < set(offsets(b[-1])):
                bad.append([locus,"not_nested"])
            elif locus in base_rows:
                bad.append([locus,"strict_changed"])
            elif view == "ZL_EVA":
                changed[a[0]].append((locus,a,b))
            else:
                bad.append([locus,"IT_changed"])
        if view == "IT_EVA":
            assert base_rows == separate == merged and not bad
        assert all(base_rows[locus] == separate[locus] == merged[locus] for locus in base_rows)
        correspondence[view] = dict(matched=len(both), identical=identical, only_split=unmatched_separate,
                                    only_join=unmatched_merged, inadmissible=bad)
    book, fits = {}, {}
    zl = strict_rows["ZL_EVA"]
    for fold in range(5):
        material = [r for r in zl if r["fold"]!=fold]
        training = sorted({r["group"] for r in material})
        selected = sorted(g for g in changed if folds[g]==fold)
        assert not set(training)&set(selected)
        model, evidence = fit(material,audit)
        fits[str(fold)] = dict(training=training, held=selected, fit=evidence)
        checkpoint(dict(stage="FIT_SEALED", fold=fold))
        for group in selected:
            assert group not in book
            book[group] = group_result(changed[group],model,audit,budget)
            checkpoint(dict(stage="GROUP_COMPLETE", group=group, n=book[group]["census"]["lines"]))
    assert set(changed)==set(book)
    assert correspondence["ZL_EVA"]["matched"]==(
        correspondence["ZL_EVA"]["identical"]+len(correspondence["ZL_EVA"]["inadmissible"])+
        sum(x["census"]["lines"] for x in book.values()))
    total = Counter()
    for item in book.values():
        total.update(item["census"])
    support = len(book)>=MIN_GROUPS and total["lines"]>=MIN_LINES
    groups_with_exclusion = sum(b["census"]["individually_forbidden"]>0 for b in book.values())
    broad = groups_with_exclusion>=10 and 20*total["individually_forbidden"]>=total["admitted_optional_sites"]
    if not support:
        outcome = "UNASSESSABLE"
    elif total["incompatible_common_lines"]:
        outcome = "COMMON_PRESERVATION_CONTRADICTED"
    elif total["minimum_removed"]:
        outcome = "COMMON_COMPATIBLE_OPTIONAL_EXCLUSIONS"
    else:
        outcome = "COMMON_COMPATIBLE_OPTIONAL_UNRESOLVED"
    return dict(outcome=outcome, source_policy_counts=old_census, protected_access=False,
                policy_correspondence=correspondence, panels=book, fits=fits, totals=dict(total),
                support=dict(lines=total["lines"],groups=len(book),passes=support),
                optional_panel_reach=dict(groups_with_exclusion=groups_with_exclusion, broad=broad))


def qualify():
    from itertools import product, combinations
    pieces={"a","b","c","ab","bc"}
    dictionary=fragments.buckets(pieces)
    reverse=fragments.buckets(p[::-1] for p in pieces)
    model=(dictionary, lambda x: fragments.assemble(x,dictionary),
           lambda x: fragments.assemble(x[::-1],reverse))
    for audit in (False, True):
        a = line_result("abc",[0,3],[1,2],model,audit)
        assert a == dict(full_min=2,common_extra=0,split_extra=1,
                         individually_forbidden=[],minimum_removed=1)
        assert line_result("ab",[0,2],[1],model,audit)["individually_forbidden"] == [1]
        b = line_result("ab",[0,1,2],[],model,audit)
        assert b["common_extra"] == 1 and b["minimum_removed"] is None
        for size in range(2,6):
            for chars in product("abc",repeat=size):
                tape="".join(chars)
                possible=set(range(1,size))
                minimum=model[1](tape)[-1]
                paths=[set(c) for k in range(size) for c in combinations(sorted(possible),k)
                       if len(c)+1==minimum and all(tape[a:b] in pieces
                                                   for a,b in zip((0,*c),(*c,size)))]
                for optional in (possible,{1},{size-1},{1,size-1}):
                    floor, forbidden, maximum = segment(tape,optional,model,audit)
                    assert floor==minimum and paths
                    assert set(forbidden)==optional-set.union(*paths)
                    assert maximum==max(len(c&optional) for c in paths)


def owned_records():
    for row, split, folds in grouped.owned_records():
        for policy in POLICIES:
            yield row | dict(view=row["source"]+"|"+policy), split, folds
        if row["source"] == "ZL":
            page, line = row["locus_id"].rsplit(".",1)
            loc = page+"."+str(20000+int(line))
            for policy, words in (("uncertain-join-v1",["q","ab","abc"]),
                                  ("uncertain-split-v1",["q","a","b","abc"])):
                yield row | dict(view="ZL|"+policy,locus_id=loc,tokens=words,
                                 source_line_start=row["source_line_start"]+20000,
                                 source_line_end=row["source_line_end"]+20000), split, folds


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
            for r, split, folds in owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert result["support"]["passes"] and result["totals"]["individually_forbidden"]>0
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["paired split and join readings at the exact same tape and common cuts",
                     "independent optimal path and maximum optional-retention recurrences",
                     "individual versus joint incompatibility, unchanged IT control and complete invented paths"]))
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
