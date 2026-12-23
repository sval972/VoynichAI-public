"""Select a disjoint matched y/q ink panel without opening any pixels."""
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1460 as runtime

base, archive, encode = runtime.base, runtime.archive, runtime.encode
OUT = "results/E1461"
REG = "data/metadata/E1461_registration.json"
CLOSURE = "data/metadata/E1444_exposure_and_closure.json"
CANVASES = "data/metadata/yale_canvases.json"
CAP = runtime.CAP


def sources():
    closure = base.load(CLOSURE)
    assert closure["producer"]["status"] == "COMPLETE" and closure["auditor"]["status"] == "AUDIT_PASS"
    return {phase: closure[phase]["outputs"] for phase in ("producer", "auditor")}


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode("utf8")).hexdigest()


def mapping(inventory):
    options = defaultdict(list)
    for canvas in inventory["canvases"]:
        labels = [v for series in canvas["label"].values() for v in series]
        images = canvas["images"]
        if len(labels) == len(images) == 1 and re.fullmatch(r"[0-9]+[rv]", labels[0]):
            if images[0]["format"] == "image/jpeg":
                options["f"+labels[0]].append(dict(url=images[0]["id"], canvas_id=canvas["canvas_id"],
                                                   width=canvas["width"], height=canvas["height"]))
    return {page: a[0] for page, a in options.items() if len(a) == 1}


def rank_pairs(page, rows, audit):
    if audit:
        pairs = [(page, a[0], a[1], b[0], b[1]) for a, b in product(rows, repeat=2)
                 if a[2] and not b[2] and a[3] == b[3] and a[0] != b[0]]
    else:
        bins = defaultdict(lambda: ([], []))
        for locus, index, q, cell, _ in rows:
            bins[cell][q].append((locus, index))
        pairs = [(page, *a, *b) for no, yes in bins.values() for a, b in product(yes, no) if a[0] != b[0]]
    return sorted(pairs, key=lambda row: (digest(row), row))


def select(pairs, audit):
    chosen, seen = [], set()
    if audit:
        for _ in range(4):
            pair = next((p for p in pairs if p[1] not in seen and p[3] not in seen), None)
            if pair is None:
                break
            seen.update((pair[1], pair[3]))
            chosen.append(pair)
    else:
        for pair in pairs:
            if pair[1] in seen or pair[3] in seen:
                continue
            seen.update((pair[1], pair[3]))
            chosen.append(pair)
            if len(chosen) == 4:
                break
    return [list(p) for p in chosen]


def prepare(old, split, folds, images, excluded, audit):
    eligible = defaultdict(list)
    tallies = Counter()
    status = Counter()
    loci, witness_ids = set(), (set(), set())
    for row in old["records"]:
        locus, page, group = (row[k] for k in ("locus", "page", "group"))
        assert locus not in loci
        loci.add(locus)
        assert split[group]["split"] == "train" and page in split[group]["pages"] and row["fold"] == folds[group]
        status[row["status"]] += 1
        for values, index in zip(witness_ids, row["source_indices"], strict=True):
            if index is not None:
                assert type(index) is int and index >= 0 and index not in values
                values.add(index)
        targets = row.get("targets", [])
        tallies["matched_loci"] += bool(targets)
        tallies["masked_rejected"] += len(row.get("rejected", []))
        last_position = 0
        for i, left, right, role, y1, y2, q1, q2, *_ in targets:
            assert i > last_position and 1 <= left <= 5 and 1 <= right <= 5 and role in ("second", "inner", "last")
            last_position = i
            assert y1 == y2 and q1 == q2 and None not in row["source_indices"] and row["status"] == "SAME_COUNT"
            tallies["junctions"] += 1
            tallies["all_q"] += q1
            if not y1:
                tallies["nonterminal_y"] += 1
            elif page in excluded:
                tallies["known_page_exclusion"] += 1
            elif page not in images or not re.fullmatch(re.escape(page)+r"\.[0-9]+", locus):
                tallies["unmapped_page_or_locus"] += 1
            else:
                tallies["eligible_q" if q1 else "eligible_control"] += 1
                eligible[page].append((locus, i, q1, (left, right, role), row["source_indices"]))
    assert sum(status.values()) == len(loci)
    assert tallies["junctions"] == sum(tallies[k] for k in ("nonterminal_y", "known_page_exclusion",
                                                            "unmapped_page_or_locus", "eligible_q", "eligible_control"))
    pages = {}
    for page, rows in sorted(eligible.items()):
        ranked = rank_pairs(page, rows, audit)
        pages[page] = dict(eligible=[[a, b, c, list(d), e] for a, b, c, d, e in sorted(rows)],
                           candidate_pairs=len(ranked), pair_order_digest=digest(ranked),
                           selected=select(ranked, audit), image=images[page])
    ready = sorted((p for p, data in pages.items() if len(data["selected"]) == 4), key=lambda p: (digest(p), p))
    counts = dict(tallies) | dict(loci=len(loci), states=dict(status), eligible_pages=len(pages),
                                  pages_with_pairs=sum(p["candidate_pairs"] > 0 for p in pages.values()),
                                  candidate_pairs=sum(p["candidate_pairs"] for p in pages.values()),
                                  max_disjoint=max((len(p["selected"]) for p in pages.values()), default=0), ready_pages=len(ready))
    return dict(outcome="READY_FOR_HISTORY_ONLY" if ready else "UNASSESSABLE_PANEL_SUPPORT",
                support=counts, pages=pages, history_candidates=ready[:3])


def evaluate(read, audit):
    phase = "auditor" if audit else "producer"
    data = read(f"results/E1444/{phase}.json.gz")
    reg = base.load(REG)
    previous = base.load(CLOSURE)["auditor"]
    assert data["alignment"] == previous["alignment"] and data["outcome"] == previous["outcome"]
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    result = prepare(data, split, folds, mapping(base.load(CANVASES)), set(reg["excluded_known_pages"]), audit)
    s = result["support"]
    full = previous["views"]["ZL_EVA"]["full"]["support"]
    assert s["states"] == data["alignment"]["loci"] and s["matched_loci"] == data["alignment"]["matched_loci"]
    assert s["masked_rejected"] == data["alignment"]["rejected_junctions"]
    assert s["junctions"] == full["junctions"] and s["all_q"] == full["positives"]
    return result


def selfcheck(audit):
    page = "f8r"
    rows = [(f"{page}.{i}", 2, i % 2 == 0, (3, 3, "inner"), [i, i+20]) for i in range(8)]
    paired = rank_pairs(page, rows, audit)
    assert len(paired) == 16 and paired == rank_pairs(page, list(reversed(rows)), not audit)
    selected = select(paired, audit)
    assert selected == select(paired, not audit) and len(selected) == 4
    assert len({p[i] for p in selected for i in (1, 3)}) == 8
    assert len(select(rank_pairs(page, rows[:-1], audit), audit)) == 3
    assert not rank_pairs(page, [rows[0], (rows[0][0], 3, False, rows[0][3], [0, 20])], audit)
    canvas = dict(label={"none":["8r"]}, images=[dict(id="owned.jpg", format="image/jpeg")],
                  canvas_id="owned", width=100, height=200)
    assert list(mapping(dict(canvases=[canvas]))) == [page]
    assert not mapping(dict(canvases=[canvas, canvas]))
    source = dict(records=[dict(locus=locus, page=page, group="g", fold=1, status="SAME_COUNT",
                                source_indices=indices, targets=[[i, *cell, True, True, q, q]])
                           for locus, i, q, cell, indices in rows])
    split = {"g": dict(split="train", pages=[page])}
    folds = {"g": 1}
    images = mapping(dict(canvases=[canvas]))
    assert prepare(source, split, folds, images, set(), audit)["history_candidates"] == [page]
    assert prepare(source, split, folds, images, {page}, audit)["support"]["known_page_exclusion"] == 8
    assert prepare(source, split, folds, {}, set(), audit)["support"]["unmapped_page_or_locus"] == 8
    try:
        prepare(source, {"g": dict(split="val", pages=[page])}, folds, images, set(), audit)
    except AssertionError:
        pass
    else:
        raise AssertionError("Non-TRAIN source must be refused")
    fixture = dict(pages={f"f{i}r": dict(eligible=[rows[0]]*130, selected=selected) for i in range(100)})
    raw = encode(fixture)
    assert len(raw)+32768 < CAP and json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == json.loads(raw)
    return len(raw)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert reg["owned_archive_bytes"] == owned_bytes
    if preflight:
        print(f"{phase}: disjoint matching, TRAIN isolation and {owned_bytes:,}-byte owned envelope passed")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path, digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path, allowed[path], cap=CAP))

            result = evaluate(read, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            path = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {path: base.sha(path)}
            base.near(result, base.readgz(path), "physical-contact panel selection")
        output = f"{OUT}/{phase}.json.gz"
        raw = encode(result)
        assert len(raw) < CAP
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], support=result["support"], history_candidates=result["history_candidates"],
                       outputs={output: base.sha(output)}, archive_bytes=len(raw), sources_consumed=consumed,
                       seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
