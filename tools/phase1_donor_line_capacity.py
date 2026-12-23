"""Width-only admission for line-choice recovery on the existing instrumented E2359 book."""
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path

from src.statistics.campaign_books import observation, ordered_pages
from tools.campaign_copy_bounds import pairs

BASE = Path("results/E2359")
REFERENCE = BASE / "calibration_v1/reference/timm_0"
DEST = Path("results/preparation/phase1/selected_line_capacity.json")
BOOK = "218d2b290daf048d766569d2d90b2672cf3102f5b93f8c5378f04d8d694cf22d"
TRACE = "cd252100eac2da28492a37f07d25f44046d3347888e131c30277b5ec4eb68a85"
OUTPUT = "bcf234049613a2b25e938e00a6a8f4dddb03e0a98f2f76c1be300c9b975bf16f"


def checked(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(path)
    return raw


def source():
    original = checked(REFERENCE / "timm/generate/generated_text.txt", OUTPUT)
    replay = checked(Path("tmp/E2359_donor_trace_v1/generate/generated_text.txt"), OUTPUT)
    assert original == replay
    widths = {(p, i): tuple(map(len, words)) for p, i, words in
              json.loads(gzip.decompress(checked(REFERENCE / "known_book.json.gz", BOOK)))}
    trace = {(p, i): rows for p, i, rows in
             json.loads(gzip.decompress(checked(BASE / "timm_donor_trace.json.gz", TRACE)))}
    pages = ordered_pages()
    coords = [(p["page"], i) for p in pages for i in range(1, p["maximum"] + 1)]
    limits = {}
    lines_in_page = 1  # displayed seed, absent from lineArrays
    for p in pages:
        for i in range(1, p["maximum"] + 1):
            lines_in_page = 0 if i == p["maximum"] else lines_in_page + 1
            limits[p["page"], i] = max(1, lines_in_page - 2)
    assert set(coords) == set(trace) == set(widths)
    for ix, loc in enumerate(coords):
        assert len(widths[loc]) == len(trace[loc])
        for mode, d, relation in trace[loc]:
            if mode == "LOCALY":
                assert 1 <= ix - d <= limits[loc] and d >= 0
            if d < 0:
                assert relation == "unlocated_stock" and d == -1
            else:
                pg, ordinal = coords[d]
                expected = ("other_page" if pg != loc[0] else "previous_line"
                            if ordinal + 1 == loc[1] else "older_same_page")
                assert d < ix and relation == expected
    return widths, trace, coords, limits


def mixed_blocks(blocks):
    informative = {k: ds for k, ds in blocks.items() if len(set(ds)) >= 2}
    return dict(blocks=len(blocks), informative=len(informative),
                informative_slots=sum(map(len, informative.values())),
                repeated_slots=sum(len(ds) - len(set(ds)) for ds in informative.values()),
                distinct_labels=sum(len(set(ds)) for ds in informative.values()),
                supported_lines=len({k[0] for k in informative}),
                layout_groups=len({k[1] for k in informative}))


def assess(w, widths, trace, coords, limits, raw):
    # The historical observation function also indexes opening tokens. Its only
    # operation on those tokens is len(); dummy bytes expose width alone.
    dummy = {loc: tuple(bytes(n) for n in ws) for loc, ws in widths.items()}
    rows, _ = observation(dummy, w)
    visible = {(r["page"], r["ordinal"]): (r["group"], r["fold"]) for r in rows}
    legacy = {(p, i+1) for _, p, i, _, _ in pairs(rows)}
    old = Counter(mode for loc in legacy for mode, _, _ in trace[loc][1:])
    prior = json.loads((BASE / "timm_donor_summary.json").read_bytes())[w]
    assert old == prior["modes"] and old.total() == prior["targets"]
    pagewidths = Counter((p, widths[p, i][2]) for p, i in visible if i >= 6 and len(widths[p, i]) >= 4)
    stages = defaultdict(set)
    modes = Counter()
    occurrences = Counter()
    blocks = [defaultdict(list) for _ in range(3)]
    groups = defaultdict(set)
    for loc, (g, f) in visible.items():
        p, i = loc
        for j, (mode, d, relation) in enumerate(trace[loc]):
            modes[mode] += 1
            occurrences[relation] += 1
            if d < 0 or coords[d][0] != p or coords[d] not in visible:
                continue
            occurrences["same_page_visible_donor"] += 1
            key = (loc, g, mode, widths[loc][j], len(widths[coords[d]]))
            for level, table in enumerate(blocks):
                table[key[:3 + level]].append(d)
        if loc not in raw:
            continue
        def add(name):
            stages[name].add(loc)
            groups[name, f].add(g)
        add("target_visible")
        donor = coords[trace[loc][2][1]]
        if donor not in visible:
            continue
        add("donor_visible")
        legal = [(p, k) for k in range(max(1, i-limits[loc]), i) if (p, k) in visible]
        assert donor in legal
        if len(legal) < 2:
            continue
        add("two_visible")
        if any(k != donor and len(widths[k]) == len(widths[donor]) for k in legal):
            add("equal_donor_opportunity")
        if len(legal) >= 3:
            add("three_visible")
            if pagewidths[p, widths[loc][2]] >= 2:
                add("three_and_width_control")
        if loc in legacy:
            add("two_in_legacy")
    summary = {}
    for name, locs in stages.items():
        summary[name] = dict(count=len(locs), pages=len({p for p, i in locs}),
                             groups=len({visible[l][0] for l in locs}),
                             folds=[dict(slots=sum(visible[l][1] == f for l in locs),
                                         groups=len(groups[name, f])) for f in (0, 1)])
    return dict(modes=modes, occurrences=occurrences, stages=summary, legacy=old,
                mixed=[mixed_blocks(b) for b in blocks]), stages


def main():
    widths, trace, coords, limits = source()
    raw = {loc for loc in coords if loc[1] >= 6 and len(widths[loc]) >= 4 and
           trace[loc][2][0] == "LOCALY" and coords[trace[loc][2][1]][0] == loc[0]}
    out = dict(book_sha256=BOOK, trace_sha256=TRACE, byte_replay_sha256=OUTPUT,
               unmasked=dict(slots=len(raw), pages=len({p for p, _ in raw})))
    stages = {}
    for witness in ("IT", "ZL"):
        out[witness], stages[witness] = assess(witness, widths, trace, coords, limits, raw)
    out["shared_slots"] = {s: len(v & stages["ZL"].get(s, set())) for s, v in stages["IT"].items()}
    assert out["unmasked"] == dict(slots=2182, pages=145)
    data = (json.dumps(out, sort_keys=True, indent=2) + "\n").encode()
    if DEST.exists() and DEST.read_bytes() != data:
        raise ValueError("existing capacity record differs")
    DEST.write_bytes(data)
    print(data.decode())


if __name__ == "__main__":
    main()
