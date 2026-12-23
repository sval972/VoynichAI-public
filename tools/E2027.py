"""Localize single-codepoint operations inside explicit historical marker spans."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1847 as inference, E2024 as reference

hist, history = reference.historical, reference.history
base, page, encode = reference.base, reference.page, reference.encode
SOURCE = reference.SOURCE
OUT = "results/E2027"
REG = "data/metadata/E2027_registration.json"
PROTOCOL = "experiments/E2027_MARKED_INSERTION_LOCALIZATION_PROTOCOL.md"
CODE = "tools/E2027.py"
TESTS = ("COVERAGE", "EDGE_ERROR")


def deletions(short, long, audit):
    if len(long) != len(short) + 1:
        return []
    if audit:
        return [i for i in range(len(long)) if long[:i] + long[i + 1:] == short]
    pre = next((i for i, (a, b) in enumerate(zip(short, long)) if a != b), len(short))
    tail = next((i for i, (a, b) in enumerate(zip(reversed(short), reversed(long))) if a != b), len(short))
    return list(range(len(short) - tail, pre + 1))


def disposition(row, audit):
    sf, lg = row["facs"], row["dipl"]
    chunks = row["outside_chunks"]
    spans = row["spans"]
    assert len(lg) and len(sf)
    marked = []
    surface = deletions(sf, lg, audit)
    changed = [i for i, s in enumerate(spans) if s["facs"]["text"] != s["dipl"]["text"]]
    assert changed
    bounds = None
    if len(changed) == 1:
        i = changed[0]
        before, after = spans[i]["facs"]["text"], spans[i]["dipl"]["text"]
        start = sum(len(x) for x in chunks[:i+1]) + sum(len(s["dipl"]["text"]) for s in spans[:i])
        assert lg[start:start + len(after)] == after
        bounds = [i, start, start + len(after)]
        marked = [start + j for j in deletions(before, after, audit)]
        assert set(marked) <= set(surface)
        if audit:
            assert all(lg[:j] + lg[j + 1:] == sf for j in marked)
    status = ("PURE_MARKED" if marked else "MULTIPLE_CHANGED_SPANS" if surface and len(changed) > 1 else
              "SURFACE_ONLY" if surface else "NO_SURFACE" if len(lg) == len(sf) + 1 else "WIDTH_DIFFERS")
    return [status, len(sf), len(lg), len(changed), bounds, surface, marked]


def edges(sites, width):
    return [int(j in sites) for j in (0, width - 1)]


def page_counts(records):
    out = Counter()
    for label, short, long, changed, bounds, surface, marker in records.values():
        out["changed"] += 1
        out[label] += 1
        out["surface_eligible"] += bool(surface)
        out["surface_ambiguous"] += len(surface) > 1
        surf = edges(surface, long)
        actual = edges(marker, long)
        assert all(a >= b for a, b in zip(surf, actual, strict=True))
        out["surface_edge"] += any(surf)
        out["marker_edge"] += any(actual)
        out["surface_edge_complex"] += any(surf) and not marker
        if marker:
            out["marked_ambiguous"] += len(marker) > 1
            out["pure_surface_edge"] += any(surf)
            out["unmatched_first"] += surf[0] - actual[0]
            out["unmatched_last"] += surf[1] - actual[1]
            out["all_edges_wrong"] += any(surf) and not any(actual)
    return dict(out)


def source(raw, audit, budget, progress, owned):
    ids = set()
    pages = defaultdict(dict)
    status = defaultdict(Counter)
    digests = defaultdict(sha256)
    earlier = -1
    for i, blob in enumerate(raw.splitlines()):
        if i % 2048 == 0:
            progress(dict(stage="READ_NUMERIC_ALIGNMENT", records=i))
        row = json.loads(blob)
        rid, start = row["record_id"], row["byte_start"]
        assert rid not in ids and start > earlier
        ids.add(rid)
        earlier = start
        key = row["page_event_path"] or ""
        digests[key].update(blob + b"\n")
        role = row["status"]
        count = status[key]
        count[role] += 1
        if role == "accepted":
            assert key and row["line_event_path"]
            widths = hist.aligned_widths(row, audit)
            label = row["class"]
            count[label] += 1
            if label == "marked_changed":
                value = disposition(row, audit)
                assert value[1:3] == list(widths)
                digest = sha256(encode([rid, start])).hexdigest()
                assert digest not in pages[key]
                pages[key][digest] = value
        else:
            assert role == "excluded" and row["reason"]
    census = sum(status.values(), Counter())
    if not owned:
        assert dict(census) == hist.EXPECTED
        assert sum(n["accepted"] > 0 for n in status.values()) == 123
    identity = {p: dict(status=dict(n), source_sha=digests[p].hexdigest()) for p, n in status.items()}
    assert sum(len(g) for g in pages.values()) == census["marked_changed"]
    return pages, identity, dict(census)


def analyze(raw, audit, budget, checkpoint, owned):
    entries, identity, census = source(raw, audit, budget, checkpoint, owned)
    ledger = {}
    sums = Counter()
    for p, words in sorted(entries.items()):
        counts = page_counts(words)
        assert counts["changed"] == identity[p]["status"]["marked_changed"]
        ledger[p] = counts
        sums.update(counts)
        checkpoint(dict(stage="PAGE_COMPLETE", event=p, changed=counts["changed"]))
    totals = dict(sums)
    support = {}
    effects = {}
    endpoints = {"COVERAGE": ("PURE_MARKED", "changed"), "EDGE_ERROR": ("all_edges_wrong", "pure_surface_edge")}
    for j, k in enumerate(TESTS):
        y, n = endpoints[k]
        groups = {p: (c.get(y, 0), c[n]) for p, c in ledger.items() if c.get(n, 0)}
        breadth = sum(z[1] for z in groups.values())
        permitted = breadth >= 100 and len(groups) >= 25
        support[k] = dict(instances=breadth, pages=len(groups), numerator=sum(z[0] for z in groups.values()),
                          passes=permitted)
        if not permitted:
            effects[k] = dict(status="UNASSESSABLE")
            continue
        realized = {p: a / b for p, (a, b) in groups.items()}
        values = inference.effect(realized, 2027000 + j, audit)[0]
        values.pop("passes")
        mean = values["mean"]
        dl, dh = values["deletion"]
        lo, hi = values["range"]
        if k == "COVERAGE":
            status = ("MINORITY" if max(mean, dh, hi) < .50 else
                      "MAJORITY" if min(mean, dl, lo) > .50 else "OPEN")
        else:
            status = ("MATERIAL_ERROR" if min(mean, dl) > .01 and lo > 0 else
                      "LOW_ERROR" if max(mean, dh, hi) < .01 else "OPEN")
        effects[k] = values | dict(status=status)
    outcome = "/".join(effects[k]["status"] for k in TESTS)
    return dict(outcome=outcome, support=support, effects=effects, by_page=ledger, totals=totals,
                records=entries, identity=identity, source_counts=census, protected_access=False)


def example(page_id, line_id, one, chunks, pairs):
    marks = [{"facs": {"text": a}, "dipl": {"text": b}} for a, b in pairs]
    def word(index):
        return "".join(a + b[index] for a, b in zip(chunks[:-1], pairs, strict=True)) + chunks[-1]
    return dict(page_event_path=page_id, line_event_path=line_id, byte_start=one, record_id=f"owned-{one}",
                status="accepted", **{"class": "marked_changed"}, facs=word(0), dipl=word(1),
                spans=marks, outside_chunks=chunks)


def fixture():
    cases = [
        (["", "b"], [("a", "da")]),
        (["a", "y"], [("b", "xb")]),
        (["a", "a"], [("a", "aa")]),
        (["", "", ""], [("ab", "a"), ("a", "baa")]),
        (["x", "y"], [("a", "z")]),
        (["u", "v"], [("q", "cx")]),
    ]
    probes = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 4, 5, 5, 5]
    for pg in range(30):
        for j, k in enumerate(probes):
            a, b = cases[k]
            yield example(f"owned-page-{pg}", f"owned-line-{j // 7}", pg * 14 + j, a, b)


def qualify():
    examples = list(fixture())[:14]
    wanted = [
        ("PURE_MARKED", [0], [0]), ("PURE_MARKED", [1], [1]),
        ("PURE_MARKED", [0, 1, 2, 3], [1, 2]),
        ("MULTIPLE_CHANGED_SPANS", [2, 3], []), ("WIDTH_DIFFERS", [], []), ("NO_SURFACE", [], []),
    ]
    for r, (label, global_, local) in zip((examples[i] for i in (0, 2, 4, 6, 8, 11)), wanted, strict=True):
        for audit in (False, True):
            hist.aligned_widths(r, audit)
            got = disposition(r, audit)
            assert (got[0], got[-2], got[-1]) == (label, global_, local)
    bad = b"".join(map(encode, examples))
    for audit in (False, True):
        out = analyze(bad, audit, lambda: None, lambda _: None, True)
        assert out["outcome"] == "UNASSESSABLE/UNASSESSABLE"

def run_once(path, digest, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 512 * 1024**2 or time.monotonic() - start >= 180:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="DERIVED_E013_PAIRED_HISTORICAL"))
            consumed.append(path)
            raw = history.historical.historical.read(path, digest)
            result = analyze(raw, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            elapsed=time.monotonic() - start, peak_working_set_bytes=peak, remaining_passes_retired=True))
        raise


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        path = out + "/invented_historical.jsonl.gz"
        with gzip.open(ROOT / path, "xb") as stream:
            for record in fixture():
                stream.write(encode(record))
        for audit in (False, True):
            receipt = run_once(path, base.sha(path), out, audit, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        readout = base.readgz(out + "/producer.json.gz")
        assert readout["outcome"] == "MINORITY/MATERIAL_ERROR"
        assert readout["support"]["COVERAGE"] == dict(instances=420, numerator=180, pages=30, passes=True)
        assert readout["support"]["EDGE_ERROR"] == dict(instances=120, numerator=60, pages=30, passes=True)
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                    error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, complete=receipt,
        checks=["same identity and explicit chunk reconstruction", "edge, interior and ambiguous alias",
                "surface-only and no single-unit relation", "support miss", "both full invented phases"]))
    print(out + "/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not SOURCE.keys() & reg["bindings"].keys()
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"] == "PASS"
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{path}"], cwd=ROOT)).hexdigest() == base.sha(path)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    print(json.dumps(run_once(*next(iter(SOURCE.items())), OUT, "--audit" in sys.argv, freeze)))


if __name__ == "__main__":
    main()
