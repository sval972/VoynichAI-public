"""Validate a separate written word's implied site against a documented mark."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2045 as previous
from tools import E2049 as precedent

known = previous.known
base, page, encode = previous.base, previous.page, previous.encode
SOURCE = previous.SOURCE
OUT = "results/E2050"
REG = "data/metadata/E2050_registration.json"
PROTOCOL = "experiments/E2050_SEPARATE_WORD_SITE_PROTOCOL.md"
CODE = "tools/E2050.py"
HARD_SECONDS = 360
MARGIN = F(1, 50)


def stock(rows):
    counts = Counter()
    lines = defaultdict(Counter)
    for _, line_id, word, _ in rows:
        counts[word] += 1
        lines[line_id][word] += 1
    return counts, lines


def indexed(word, partial):
    for j, char in enumerate(word):
        front, back = word[:j], word[j+1:]
        for pair in partial.get((len(word), j, front, back), ()):
            if char not in pair:
                yield front + pair + back, j


def checked(word, by_length):
    for longer in by_length.get(len(word) + 1, ()):
        if longer[0] != word[0] and longer[-1] != word[-1]:
            continue
        matches = known.indices(word, longer, True)
        if len(matches) == 1:
            j = matches[0]
            if word[j] not in longer[j:j+2]:
                yield longer, j


def by_length(words):
    result = defaultdict(list)
    for word in words:
        result[len(word)].append(word)
    return result


def source_rows(raw, checkpoint, budget, owned):
    rows = defaultdict(list)
    identity = defaultdict(sha256)
    counts = Counter()
    seen = set()
    prior = -1
    for i, line in enumerate(raw.splitlines()):
        if i % 2048 == 0:
            checkpoint(dict(stage="SOURCE_PROJECTION", records=i))
        row = json.loads(line)
        event = row["page_event_path"] or ""
        rid, start = row["record_id"], row["byte_start"]
        assert start > prior and rid not in seen
        prior = start
        seen.add(rid)
        identity[event].update(line + b"\n")
        status = row["status"]
        counts[status] += 1
        if status == "excluded":
            assert row["reason"]
            continue
        assert status == "accepted" and event and row["line_event_path"]
        word = row["facs"]
        assert isinstance(word, str) and word
        kind = row["class"]
        counts[kind] += 1
        assert kind in ("marked_changed", "unchanged", "marked_unchanged")
        rows[event].append(((rid, start), row["line_event_path"], word,
                            line if kind == "marked_changed" else None))
    budget()
    if not owned:
        assert dict(counts) == known.hist.EXPECTED and len(rows) == 123
    return rows, {p: h.hexdigest() for p, h in identity.items()}, dict(counts)


def partitions(width, observed, expected, written, gold, answer):
    distinctive = Counter()
    all_local = [0, 0, 0]
    for candidate, j, weight in observed:
        label = 0 if candidate == answer else 1 if j == gold else 2
        if label == 0:
            assert j == gold
        all_local[label] += weight
        if label != 0 and candidate in written:
            distinctive[j] += weight
    fitted = Counter()
    for candidate, j, weight in expected:
        if candidate != answer:
            fitted[j] += weight
    distinct_total = distinctive.total()
    if distinct_total:
        assert 0 < len(distinctive) <= len(fitted) and not distinctive.keys() - fitted.keys()
    assert sum(all_local[1:]) >= distinct_total
    return [width, gold, *all_local, distinctive[gold], distinct_total,
            fitted[gold], fitted.total(), len(fitted)]


def records_on_page(rows, written, fitted_index, other_candidates, audit, budget):
    local, lines = stock(rows)
    local_index = by_length(local) if audit else previous.matching_index(local)[0]
    local_candidates = {}
    output = {}
    candidates = checked if audit else indexed
    for identity, line_id, word, annotation in rows:
        if annotation is None:
            continue
        row = json.loads(annotation)
        status, width, _, _, gold, _ = known.location(row, audit)
        if status != "EXACT_MARKER":
            continue
        budget()
        if word not in other_candidates:
            other_candidates[word] = [(b, j, written[b]) for b, j in candidates(word, fitted_index)]
        if word not in local_candidates:
            local_candidates[word] = list(candidates(word, local_index))
        if audit:
            # Accumulate by original line; never subtract counts from the query line.
            other_lines = [words for other_line, words in lines.items() if other_line != line_id]
            counts = [(b, j, sum(words[b] for words in other_lines)) for b, j in local_candidates[word]]
            observed = [(b, j, n) for b, j, n in counts if n]
        else:
            dropped = lines[line_id]
            observed = [(b, j, local[b] - dropped[b]) for b, j in local_candidates[word]
                        if local[b] > dropped[b]]
        measured = partitions(width, observed, other_candidates[word], written, gold, row["dipl"])
        key = sha256(encode(list(identity))).hexdigest()
        assert key not in output
        output[key] = measured
    return output


def assessment(ledger, audit):
    categories = Counter()
    rates = {}
    measured = local_total = local_correct = 0
    for event, book in ledger.items():
        values = []
        for r in book.values():
            _, _, exact, same, wrong, obs_same, obs_total, fit_gold, fit_total, sites = r
            categories.update(cases=1, exact_pairs=exact, same_site_different_output=same,
                              different_site_pairs=wrong, any_local=int(bool(exact + same + wrong)),
                              exact_local=int(bool(exact)),
                              only_literal_local=int(bool(exact) and not (same or wrong)),
                              nonliteral_local=int(bool(same + wrong)),
                              familiar_nonliteral_local=int(bool(obs_total)))
            if not obs_total:
                categories["no_familiar_nonliteral_local"] += 1
            elif not fit_gold:
                categories["gold_site_unreachable"] += 1
            elif sites == 1:
                assert obs_same == obs_total
                categories["fit_sole_site"] += 1
            else:
                assert 0 < fit_gold < fit_total
                values.append((F(obs_same, obs_total), F(fit_gold, fit_total)))
                local_correct += obs_same
                local_total += obs_total
        if values:
            measured += len(values)
            rates[event] = [sum(v[i] for v in values) / len(values) for i in range(2)]
    n = len(rates)
    eligible = measured >= 100 and n >= 25
    result = dict(status="UNASSESSABLE", counts=dict(categories), scored=measured, scored_pages=n,
                  observed_correct=local_correct, observed_total=local_total,
                  rates={p: [str(x) for x in v] for p, v in sorted(rates.items())})
    if n:
        result["mean_agreement"] = float(sum(v[0] for v in rates.values()) / n)
        result["mean_reference"] = float(sum(v[1] for v in rates.values()) / n)
    if eligible:
        delta = {p: [row[0] - row[1]] * 2 for p, row in rates.items()}
        effect = previous.roles.statistic(delta, 2050000, audit, MARGIN)
        result.update(status=previous.edits.decision(effect), effect=effect)
    return result


def evaluate(raw, audit, budget, checkpoint, owned):
    pages, identity, counts = source_rows(raw, checkpoint, budget, owned)
    page_types = {p: {r[2] for r in rows} for p, rows in pages.items()}
    folds = {p: previous.fold_for(p) for p in pages}
    ledger, binding = {}, {}
    for f in sorted(set(folds.values())):
        fit = sorted(p for p, k in folds.items() if k != f)
        held = sorted(p for p, k in folds.items() if k == f)
        written = Counter()
        for p in fit:
            written.update(page_types[p])
        assert written
        index = by_length(written) if audit else previous.matching_index(written)[0]
        binding[str(f)] = dict(fit_pages=fit, held_pages=held, n_types=len(written),
                               stock_sha=sha256(encode(sorted(written.items()))).hexdigest())
        checkpoint(dict(stage="WRITTEN_ONLY_FIT", fold=f, types=len(written), pages=len(fit)))
        other_candidates = {}
        for p in held:
            ledger[p] = records_on_page(pages[p], written, index, other_candidates, audit, budget)
            checkpoint(dict(stage="MARKED_PAGE_SCORED", fold=f, event=p, cases=len(ledger[p])))
    if not owned:
        assert sum(map(len, ledger.values())) == 9231 and all(ledger.values())
    result = assessment(ledger, audit)
    return dict(outcome=result["status"], assessment=result, source_manifest=identity,
                counts=counts, folds=binding, ledger=ledger, protected_access=False)


def fixture():
    i = 0
    for p in range(40):
        event = f"owned-{p:02d}"
        for _ in range(4):
            yield known.prior.example(event, "target", i, ["a", "c"], [("b", "xx")])
            i += 1
        for line, word in (("target", "auuc"), ("else", "axxc"), ("else", "ayyc"),
                           ("else", "ayyc"), ("else", "ayyc"), ("else", "xxbc"),
                           ("third", "xxbc"), ("else", "abzz"), ("other", "azbc")):
            yield previous.plain(event, line, i, word)
            i += 1
        if p % 2 == 0:
            yield previous.plain(event, "third", i, "ayyc")
            i += 1


def qualify():
    words = Counter({"axxc": 2, "ayyc": 3, "xxbc": 1, "abzz": 2, "abbc": 8, "ac": 7})
    a = dict(indexed("abc", previous.matching_index(words)[0]))
    b = dict(checked("abc", by_length(words)))
    assert a == b == {"axxc": 1, "ayyc": 1, "xxbc": 0, "abzz": 2}
    expected = [(w, j, words[w]) for w, j in a.items()]
    measured = partitions(3, [("axxc", 1, 2), ("ayyc", 1, 4), ("xxbc", 0, 3),
                             ("zzbc", 0, 1)], expected, words, 1, "axxc")
    assert measured == [3, 1, 2, 4, 4, 4, 7, 3, 6, 3]
    # Endpoint prefilter and uniqueness checked over every short and long ternary form.
    from itertools import product
    longs = {"".join(chars) for w in range(3, 6) for chars in product("abc", repeat=w)}
    shapes = previous.matching_index(longs)[0]
    lengths = by_length(longs)
    for n in range(2, 5):
        for chars in product("abc", repeat=n):
            short = "".join(chars)
            novel = {w: j for w, j in checked(short, lengths)}
            assert novel == dict(indexed(short, shapes))
            for w in novel:
                assert not known.prior.deletions(short, w, True)


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for row in fixture():
                f.write(encode(row))
        digest = base.sha(p)
        run_once(p, digest, out, False, "0" * 40, True)
        precedent.verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")["assessment"]
        assert result["scored"] == 160 and result["scored_pages"] == 40
        assert result["counts"]["exact_pairs"] == 160
        assert result["counts"]["same_site_different_output"] == 560
        assert result["counts"]["different_site_pairs"] == 480
        assert result["status"] == "POSITIVE"
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(
            error_type=type(error).__name__, error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(
        status="PASS", source_payload_reads=0, protected_payload_reads=0, complete=receipt,
        checks=["source-blocked invented full path and completion receipt",
                "three-symbol enumeration vs independent complete word check",
                "line exclusion, repeated separate words, exact answer exclusion and unfamiliar proxy",
                "known agreement over the finite reference"]))
    print(out + "/qualification.json")


def run_once(path, digest, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 764 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E013_PAIRED_ONLY"))
            consumed.append(path)
            raw = previous.archive.read(path,digest)
            result = evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise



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
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        precedent.verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
