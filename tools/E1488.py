"""Bound an agreed TRAIN e-repeat panel before any physical source access."""
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1480 as prior
from tools.E1461 import mapping as previous_mapping, digest

base, archive, encode = prior.base, prior.archive, prior.encode
OUT, REG = "results/E1488", "data/metadata/E1488_registration.json"
MAP = "data/metadata/yale_canvases.json"
MAP_HASH = "502adcf4c277b8269c779166290a34baf1376866f57e15165c08377aa3c518f5"
CAP, SECONDS = 8*1024**2, 90


def sources():
    return {phase: {p: h for p, h in original.items() if p.endswith('frame.json.gz')} | {MAP: MAP_HASH}
            for phase, original in prior.sources().items()}


def mapping(inventory, audit):
    if not audit:
        return previous_mapping(inventory)
    possibilities = defaultdict(list)
    for c in inventory["canvases"]:
        labels = sum((list(v) for v in c["label"].values()), [])
        if len(labels) != 1 or not re.fullmatch(r"\d+[rv]", labels[0]) or len(c["images"]) != 1:
            continue
        image = c["images"][0]
        if image["format"] == "image/jpeg":
            possibilities["f"+labels[0]].append(dict(url=image["id"], canvas_id=c["canvas_id"], width=c["width"], height=c["height"]))
    return {p: rows[0] for p, rows in possibilities.items() if len(rows) == 1}


def kind(word, audit):
    if audit:
        positions = [i for i, c in enumerate(word) if c == "e"]
        remote = [(a, b) for a, b in combinations(positions, 2) if b-a >= 3]
    else:
        remote = [(a, b) for a in range(len(word)) for b in range(a+3, len(word)) if word[a] == word[b] == "e"]
    if remote:
        return "target", list(min(remote))
    if "ee" in word:
        start = word.index("ee")
        return "control", [start, start+1]
    return None, None


def anchors(row, audit):
    words = row["line"].split(" ")
    result, excluded = {}, Counter()
    if audit:
        for j in range(1, len(words)-1):
            triple = tuple(words[j-1:j+2])
            matches = [k for k in range(1, len(words)-1) if tuple(words[k-1:k+2]) == triple]
            arm, signs = kind(words[j], audit)
            if arm is None:
                continue
            if len(matches) != 1:
                excluded["nonunique_local_anchor"] += 1
            else:
                result[triple] = dict(index=j, arm=arm, sign_indices=signs)
    else:
        triples = [tuple(words[j-1:j+2]) for j in range(1, len(words)-1)]
        frequencies = Counter(triples)
        for j, triple in enumerate(triples, 1):
            arm, signs = kind(words[j], audit)
            if arm is None:
                continue
            if frequencies[triple] != 1:
                excluded["nonunique_local_anchor"] += 1
            else:
                result[triple] = dict(index=j, arm=arm, sign_indices=signs)
    return result, excluded


def order(record):
    return digest(record), encode(record)


def panel(records, audit):
    by_arm = {arm: {} for arm in ("target", "control")}
    for record in sorted(records, key=order):
        by_arm[record["arm"]].setdefault(record["locus"], record)
    target, control = by_arm["target"], by_arm["control"]
    capacity = min(len(target), len(control), len(set(target) | set(control))//2)
    b = min(4, capacity)
    chosen, used = [], set()
    candidates = sorted(target.values(), key=order)
    if audit:
        for _ in range(b):
            item = next(r for r in candidates if r["locus"] not in used and len(set(control)-used-{r["locus"]}) >= b)
            chosen.append(item)
            used.add(item["locus"])
    else:
        for item in candidates:
            if len(chosen) == b:
                break
            if len(set(control)-used-{item["locus"]}) >= b:
                chosen.append(item)
                used.add(item["locus"])
    for item in sorted(control.values(), key=order):
        if len(chosen) == 2*b:
            break
        if item["locus"] not in used:
            chosen.append(item)
            used.add(item["locus"])
    assert len(chosen) == 2*b and len(used) == len(chosen)
    return dict(target_lines=len(target), control_lines=len(control), union_lines=len(set(target) | set(control)),
                balanced_capacity=capacity, selected=chosen, selected_per_arm=b)


def prepare(frames, split, folds, images, excluded, audit):
    indexes = {}
    for view, frame in frames.items():
        base.validate_frame(frame, split, folds, base.ALPHABET)
        indexes[view] = {r["locus"]: r for r in frame}
        assert len(indexes[view]) == len(frame)
    zl, it = (indexes[v] for v in base.VIEWS)
    tallies, rejected = Counter(), []
    eligible = defaultdict(list)
    for locus in sorted(set(zl) | set(it)):
        tallies["all_loci"] += 1
        if locus not in zl or locus not in it:
            reason = "missing_ZL" if locus not in zl else "missing_IT"
            tallies[reason] += 1
            rejected.append(dict(locus=locus, reason=reason))
            continue
        a, b = zl[locus], it[locus]
        assert all(a[k] == b[k] for k in ("page", "group", "fold"))
        page = a["page"]
        if page in excluded:
            reason = "known_page_exclusion"
        elif "_" in a["group"]:
            reason = "composite_foldout_group"
        elif page not in images or not re.fullmatch(re.escape(page)+r"\.[0-9]+", locus):
            reason = "unmapped_page_or_locus"
        else:
            reason = None
        if reason:
            tallies[reason] += 1
            rejected.append(dict(locus=locus, page=page, reason=reason))
            continue
        tallies["eligible_loci"] += 1
        aa, exa = anchors(a, audit)
        bb, exb = anchors(b, audit)
        tallies["ZL_nonunique_anchors"] += exa["nonunique_local_anchor"]
        tallies["IT_nonunique_anchors"] += exb["nonunique_local_anchor"]
        tallies["ZL_unmatched_anchors"] += len(aa.keys()-bb.keys())
        tallies["IT_unmatched_anchors"] += len(bb.keys()-aa.keys())
        for triple in sorted(aa.keys() & bb.keys()):
            left, right = aa[triple], bb[triple]
            assert left["arm"] == right["arm"] and left["sign_indices"] == right["sign_indices"]
            record = dict(page=page, group=a["group"], fold=a["fold"], locus=locus, arm=left["arm"],
                          preceding_word=triple[0], word=triple[1], following_word=triple[2],
                          sign_indices=left["sign_indices"], source_indices=[a["source_index"], b["source_index"]],
                          token_indices=[left["index"], right["index"]])
            eligible[page].append(record)
            tallies["agreed_"+left["arm"]] += 1
    pages = {}
    for page, records in sorted(eligible.items()):
        ordered = sorted(records, key=order)
        pages[page] = panel(ordered, audit) | dict(image=images[page], anchor_order_digest=digest(ordered), anchors=ordered)
    ready = sorted((p for p, d in pages.items() if d["selected_per_arm"] == 4),
                   key=lambda p: (-pages[p]["balanced_capacity"], -pages[p]["union_lines"], digest(p), p))
    support = dict(tallies) | dict(pages=len(pages), ready_pages=len(ready),
                                   total_anchors=sum(len(d["anchors"]) for d in pages.values()))
    return dict(outcome="READY_FOR_HISTORY_ONLY" if ready else "UNASSESSABLE_PANEL_SUPPORT", support=support,
                pages=pages, history_candidates=ready[:3], rejected_loci=rejected)


def evaluate(read, audit):
    inventory = read(MAP)
    frames = {v: read(f"results/E1165/v1/{v}/frame.json.gz") for v in base.VIEWS}
    reg = base.load(REG)
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    return prepare(frames, split, folds, mapping(inventory, audit), set(reg["excluded_known_pages"]), audit)


def selfcheck(audit):
    assert kind("eace", audit) == ("target", [0, 3])
    assert kind("ee", audit) == ("control", [0, 1]) and kind("eeee", audit) == ("target", [0, 3])
    assert kind("eae", audit) == (None, None)
    assert not anchors(dict(line="a eace o a eace o"), audit)[0]
    for flags in product(range(4), repeat=5):
        records = [dict(locus=str(i), arm=arm, word="eace" if arm == "target" else "ee")
                   for i, flag in enumerate(flags) for arm, bit in (("target", 1), ("control", 2)) if flag & bit]
        p = panel(records, audit)
        q = panel(list(reversed(records)), not audit)
        assert p == q
        expected = max((b for b in range(3) if any(len(t) == len(c) == b and not set(t) & set(c)
                       for t in combinations({r['locus'] for r in records if r['arm']=='target'}, b)
                       for c in combinations({r['locus'] for r in records if r['arm']=='control'}, b))), default=0)
        assert p["balanced_capacity"] == expected
    canvas = dict(label={"none": ["8r"]}, images=[dict(id="owned.jpg", format="image/jpeg")],
                  canvas_id="owned", width=100, height=200)
    assert mapping(dict(canvases=[canvas]), audit) == mapping(dict(canvases=[canvas]), not audit)
    assert not mapping(dict(canvases=[canvas, canvas]), audit)
    frames, split, folds = {}, {"owned": dict(split="train", pages=["f8r"])}, {"owned": 0}
    for v in base.VIEWS:
        frames[v] = [dict(source_index=i, locus=f"f8r.{i+1}", page="f8r", group="owned", fold=0,
                          line="a "+("eace" if i < 4 else "ee")+" o", K=3,
                          glyphs=6 if i < 4 else 4) for i in range(8)]
    images = mapping(dict(canvases=[canvas]), audit)
    result = prepare(frames, split, folds, images, set(), audit)
    assert result["history_candidates"] == ["f8r"] and result["pages"]["f8r"]["balanced_capacity"] == 4
    assert not prepare(frames, split, folds, images, {"f8r"}, audit)["history_candidates"]
    composite = {v: [r | dict(group="joined_leaf") for r in rows] for v, rows in frames.items()}
    assert not prepare(composite, {"joined_leaf": split["owned"]}, {"joined_leaf": 0}, images, set(), audit)["history_candidates"]
    try:
        prepare(frames, {"owned": dict(split="val", pages=["f8r"])}, folds, images, set(), audit)
    except AssertionError:
        pass
    else:
        raise AssertionError("Protected-role mutation admitted")
    return dict(ordinary_unique_mapping=True, remote_control_rules=True, unique_triple_anchors=True,
                exact_balanced_line_capacity=True, independent_selection=True, eight_distinct_lines=True,
                excluded_page_refused=True, composite_foldout_refused=True, protected_role_refused=True)


def require_freeze(commit):
    assert len(commit) == 40 and all(c in "0123456789abcdef" for c in commit)
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == commit
    for path in (REG, "tools/E1488.py", "experiments/E1488_PHYSICAL_REPEAT_SELECTION_PROTOCOL.md"):
        assert sha256(subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)).hexdigest() == base.sha(path)


def main(audit, preflight):
    checks = selfcheck(audit)
    reg = base.load(REG)
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and checks == reg["scientific_checks"]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: anchor, role, exact capacity and independent panel checks passed")
        return
    freeze = sys.argv[sys.argv.index("--freeze-commit")+1]
    require_freeze(freeze)
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed, freeze_commit=freeze))
    start, consumed = time.monotonic(), []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(path):
                assert time.monotonic()-start < SECONDS and path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path, digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                if path.endswith(".gz"):
                    raw = archive.read_once(path, allowed[path], cap=4*1024**2)
                else:
                    raw = (ROOT/path).read_bytes()
                    assert len(raw) < 4*1024**2 and sha256(raw).hexdigest() == allowed[path]
                return json.loads(raw)
            result = evaluate(read, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < SECONDS
        if audit:
            path = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {path: base.sha(path)} and receipt["freeze_commit"] == freeze
            assert result == base.readgz(path)
        raw = encode(result)
        assert len(raw) < CAP
        output = f"{OUT}/{phase}.json.gz"
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], support=result["support"],
                       history_candidates=result["history_candidates"], freeze_commit=freeze, sources_consumed=consumed,
                       outputs={output: base.sha(output)}, archive_bytes=len(raw), seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}, candidates {receipt['history_candidates']}, {receipt['seconds']:.2f} seconds")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
