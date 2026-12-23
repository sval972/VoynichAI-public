"""Observe boundaries around fixed E2210 TRAIN counterexamples on f105v."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2200 as schema

OUT = "results/E2213"
REG = "data/metadata/E2213_registration.json"
PROTOCOL = "experiments/E2213_UNSUPPORTED_PHYSICAL_BOUNDARIES_PROTOCOL.md"
SOURCE = "results/E2210/producer.json.gz"
SOURCE_SHA = "7dc6b7cb7b511a6f25beeb5bd7c6b25021559b4fcf6b07dc3a7b0f268a5eb2dd"
PALETTE = "results/preparation/20261119_unit_edit_reference/frozen_palette.json"
PALETTE_SHA = "c0f81674bc1a4d569723243573a1837edb605ea744a2eeae0f113d68ec1db2dd"
URL = "https://collections.library.yale.edu/iiif/2/1006259/full/full/0/default.jpg"
IMAGE = "data/images/E2213_f105v_1006259_original.jpg"
PAGE = "f105v"
VIEWS = ("ZL_EVA", "IT_EVA")
DIMENSIONS = (2663, 3701)
COLUMNS = ("page", "locus", "source_word_index", "word", "unfamiliar", "final",
           "donor", "ROW_remainder", "LOCAL_remainder")


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def digest(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()


def save(path, value):
    destination = ROOT / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(encoded(value))


def read_archive(path, expected):
    packed = (ROOT / path).read_bytes()
    assert len(packed) < 16 * 1024**2 and sha256(packed).hexdigest() == expected
    raw = gzip.decompress(packed)
    assert len(raw) < 16 * 1024**2
    return json.loads(raw)


def forced_cuts(word, palettes, audit=False):
    """Cuts crossed by no matching multi-codepoint model unit in either view."""
    if audit:
        return [cut for cut in range(1, len(word))
                if not any(word[start:end] in palette
                           for palette in palettes
                           for start in range(cut)
                           for end in range(cut + 1, len(word) + 1))]
    crossed = set()
    for palette in palettes:
        for unit in palette:
            if len(unit) < 2:
                continue
            start = word.find(unit)
            while start >= 0:
                crossed.update(range(start + 1, start + len(unit)))
                start = word.find(unit, start + 1)
    return sorted(set(range(1, len(word))) - crossed)


def project(archive, palettes, audit=False, checked_frames=None, full_rows=False):
    assert archive["protected_access"] is False
    assert archive["source_role"] == "DERIVED_E2208_ALL_TRAIN_FRAMES"
    assert tuple(archive["word_columns"]) == COLUMNS
    assert archive["all_segmentations_allowed"] is True
    assert archive["palette_sha256"] == PALETTE_SHA
    frames = checked_frames or {view: archive["views"][view]["frames"] for view in VIEWS}
    candidates = {}
    rows_by_view = {}
    projected_views = {}
    for view in VIEWS:
        rows = {row["locus"]: row for row in frames[view] if row["page"] == PAGE}
        assert len(rows) == sum(row["page"] == PAGE for row in frames[view])
        rows_by_view[view] = rows
        ledger = archive["views"][view]["ledger"].get("f105", {})
        entries = ledger.get("word_rows", [])
        donors = ledger.get("unit_donors", [])
        assert len(entries) == len(donors)
        projected_views[view] = dict(frames=list(rows.values()), ledger={"f105": dict(
            word_rows=[entry for entry in entries if entry[0] == PAGE],
            unit_donors=[donor for entry, donor in zip(entries, donors, strict=True) if entry[0] == PAGE])})
        found = {}
        for entry, donor in zip(entries, donors, strict=True):
            page, locus, index, word, unfamiliar, final, _, _, _ = entry
            if page != PAGE:
                continue
            row = rows[locus]
            assert row["group"] == "f105"
            words = row["text"].split(" ")
            position = row["source_word_indices"].index(index)
            assert words[position] == word and final == (position == len(words) - 1)
            if unfamiliar and not final and donor is None:
                key = (locus, index, word)
                assert key not in found
                found[key] = position
        candidates[view] = found
    if audit:
        common = [key for key in candidates[VIEWS[0]] if key in candidates[VIEWS[1]]]
    else:
        common = set(candidates[VIEWS[0]]) & set(candidates[VIEWS[1]])
    common = sorted(common, key=lambda key: (
        rows_by_view[VIEWS[0]][key[0]]["start"], key[0], key[1], key[2]))
    targets = []
    selected_lines = {}
    for number, (locus, index, word) in enumerate(common, 1):
        target = dict(id=f"T{number}", locus=locus, source_word_index=index, word=word)
        windows = []
        for view in VIEWS:
            row = rows_by_view[view][locus]
            position = candidates[view][locus, index, word]
            words = row["text"].split(" ")
            if full_rows:
                low, high = 0, len(words)
            else:
                low, high = max(0, position - 2), min(len(words), position + 3)
            windows.append(dict(words=words[low:high],
                                indices=row["source_word_indices"][low:high],
                                position=position - low))
            selected_lines.setdefault(locus, {})[view] = row
        if windows[0] != windows[1]:
            target.update(status="CONTEXT_DISAGREEMENT", contexts=windows)
            targets.append(target)
            continue
        window = windows[0]
        words, position = window["words"], window["position"]
        target["context"] = window
        if position == 0 or position == len(words) - 1:
            target["status"] = "MISSING_FLANK"
            targets.append(target)
            continue
        boundaries = []
        internals = []
        offset = 0
        for wi, spelling in enumerate(words):
            internals.extend(offset + cut for cut in forced_cuts(spelling, palettes, audit))
            offset += len(spelling)
            if wi + 1 < len(words):
                boundaries.append(offset)
        left = sum(map(len, words[:position]))
        right = left + len(word)
        center = left + right
        order = lambda cut: (abs(2 * cut - center), cut)
        spaces = sorted((cut for cut in boundaries if cut not in (left, right)), key=order)[:2]
        within = sorted(internals, key=order)[:2]
        target.update(left=left, right=right, space_controls=spaces,
                      within_controls=within, tape="".join(words))
        target["status"] = "READY" if len(spaces) == len(within) == 2 else "MISSING_CONTROLS"
        targets.append(target)
    return dict(page=PAGE, group="f105", role="DERIVED_E2210_TRAIN_F105V_BOUNDARY_PANEL",
                outcome="PANEL_READY" if len(targets) == 3 and any(t["status"] == "READY" for t in targets)
                        else "UNASSESSABLE_SELECTION",
                source_candidate_counts={view: len(candidates[view]) for view in VIEWS},
                common_candidates=len(common), targets=targets, lines=selected_lines,
                selection_projection=dict(protected_access=False,
                    source_role=archive["source_role"], word_columns=list(COLUMNS),
                    all_segmentations_allowed=True, palette_sha256=PALETTE_SHA,
                    views=projected_views),
                primed_single_observer=True, independent_physical_truth=False)


def blank_interval(observation):
    left, right = observation["left_right_edge"], observation["right_left_edge"]
    assert all(type(value) is int and 0 <= value < DIMENSIONS[0] for value in left + right)
    assert len(left) == len(right) == 2 and left[0] <= left[1] and right[0] <= right[1]
    return [max(0, right[0] - left[1] - 1), max(0, right[1] - left[0] - 1)]


def classify(gap, spaces, internals):
    assert len(spaces) == len(internals) == 2
    low_space = sum(value[0] for value in spaces) / 2
    high_space = sum(value[1] for value in spaces) / 2
    low_inner = sum(value[0] for value in internals) / 2
    high_inner = sum(value[1] for value in internals) / 2
    if low_space - high_inner < 3:
        return "UNSEPARATED_CONTROLS"
    if 4 * gap[0] >= high_inner + 3 * high_space:
        return "SPACE_LIKE"
    if 4 * gap[1] <= 3 * low_inner + low_space:
        return "WITHIN_WORD_LIKE"
    return "OVERLAP_OR_OPEN"


def assess(panel, observations):
    cases = []
    for target in panel["targets"]:
        case = dict(id=target["id"], locus=target["locus"], word=target["word"])
        raw = observations["targets"][target["id"]]
        keys = ("left", "right", "space1", "space2", "within1", "within2")
        assert set(raw) == set(keys) | {"notes"}
        intervals = {}
        for key in keys:
            value = raw[key]
            assert value["status"] in ("MEASURED", "UNLOCATED", "AMBIGUOUS_OFFSET",
                                       "CONNECTED_OR_OBSCURED")
            intervals[key] = blank_interval(value) if value["status"] == "MEASURED" else None
        if target["status"] != "READY" or any(value is None for value in intervals.values()):
            case["status"] = "UNASSESSABLE_ITEM"
        else:
            spaces = [intervals[key] for key in ("space1", "space2")]
            internals = [intervals[key] for key in ("within1", "within2")]
            ends = [classify(intervals[key], spaces, internals) for key in ("left", "right")]
            case["ends"] = ends
            case["status"] = ("BOTH_SPACE_LIKE" if ends == ["SPACE_LIKE"] * 2
                              else "HAS_WITHIN_WORD_LIKE" if "WITHIN_WORD_LIKE" in ends
                              else "OPEN_BOUNDARIES")
        case.update(intervals=intervals, notes=raw["notes"])
        cases.append(case)
    counts = dict(Counter(case["status"] for case in cases))
    if counts.get("BOTH_SPACE_LIKE", 0):
        outcome = "OBSERVED_DELIMITED_COUNTEREXAMPLE"
    elif all(case["status"] == "HAS_WITHIN_WORD_LIKE" for case in cases) and cases:
        outcome = "ALL_SELECTED_HAVE_CLOSE_SEAM"
    elif all(case["status"] == "UNASSESSABLE_ITEM" for case in cases):
        outcome = "UNASSESSABLE_PHYSICAL_PANEL"
    else:
        outcome = "OPEN_OR_MIXED_BOUNDARIES"
    return dict(outcome=outcome, cases=cases, counts=counts,
                primed_single_observer=True, independent_physical_truth=False)


def check_freeze(freeze):
    reg = load(REG)
    assert reg["source"] == {SOURCE: SOURCE_SHA}
    assert digest(REG) == sha256(subprocess.check_output(
        ["git", "show", f"{freeze}:{REG}"], cwd=ROOT)).hexdigest()
    assert all(digest(path) == expected for path, expected in reg["bindings"].items())
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    return reg


def text_phase(audit, freeze, directory=OUT, source=SOURCE, expected=SOURCE_SHA, owned=False):
    phase = "auditor" if audit else "producer"
    save(directory + f"/{phase}_started.json", dict(freeze=freeze, owned=owned))
    save(directory + f"/{phase}_source_journal.json",
         dict(source=source, sha256=expected, role="OWNED_INVENTED" if owned else "DERIVED_E2210_TRAIN_F105V"))
    begin = time.monotonic()
    try:
        archive = read_archive(source, expected)
        peak = schema.page.working_set()
        assert peak < 768 * 1024**2
        if owned:
            layout = load(directory + "/invented_layout.json")
            split, folds = layout["split"], layout["folds"]
        else:
            split, folds = schema.markers.aligned.edit.coverage.setup.layout_metadata()
        checked = schema.projected(archive, split, folds, owned)
        assert digest(PALETTE) == PALETTE_SHA
        packet = load(PALETTE)
        palettes = [set(packet["palettes"][view]) for view in ("ZL", "IT")]
        result = project(archive, palettes, audit, checked)
        if audit:
            assert result == load(directory + "/producer_panel.json")
        path = directory + f"/{phase}_panel.json"
        save(path, result)
        peak = max(peak, schema.page.working_set())
        assert peak < 768 * 1024**2
        assert time.monotonic() - begin < 30 and len(encoded(result)) < 1024**2
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", freeze=freeze,
                       seconds=time.monotonic()-begin, outcome=result["outcome"],
                       source_passes_consumed=1, peak_working_set_bytes=peak,
                       outputs={path: digest(path)})
        save(directory + f"/{phase}_complete.json", receipt)
        return receipt
    except BaseException as error:
        save(directory + f"/{phase}_original_failure.json",
             dict(type=type(error).__name__, error=str(error), source_pass_consumed=1))
        raise


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, "Unfollowed redirect", headers, fp)


def capture(attempt, freeze):
    check_freeze(freeze)
    audit = load(OUT + "/auditor_complete.json")
    assert audit["status"] == "AUDIT_PASS" and audit["outcome"] == "PANEL_READY"
    assert audit["freeze"] == freeze
    assert load(OUT + "/selection_verification.json")["status"] == "PASS"
    assert attempt in (1, 2) and not (ROOT / OUT / "source_received.json").exists()
    if attempt == 2:
        previous = load(OUT + "/requests/attempt1_result.json")
        assert not previous["success"] and previous["bytes_read"] == 0 and previous["retry_eligible"]
    prefix = OUT + f"/requests/attempt{attempt}"
    save(prefix + "_started.json", dict(url=URL, freeze=freeze))
    data, headers = bytearray(), {}
    start = time.monotonic()
    success, retry, error = False, False, None
    try:
        request = urllib.request.Request(URL, headers={"User-Agent": "VoynichAI bounded local research"})
        with urllib.request.build_opener(NoRedirect).open(request, timeout=30) as response:
            assert response.geturl() == URL
            headers = dict(response.headers.items())
            declared = response.headers.get("Content-Length")
            declared = int(declared) if declared else None
            assert declared is None or declared <= 8 * 1024**2
            while True:
                assert time.monotonic()-start < 30
                block = response.read(min(65536, 8*1024**2-len(data)+1))
                if not block:
                    break
                data.extend(block)
                assert len(data) <= 8*1024**2
            assert declared is None or declared == len(data)
        assert data[:2] == b"\xff\xd8" and time.monotonic()-start < 30
        destination = ROOT / IMAGE
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(data)
        save(OUT + "/source_received.json", dict(url=URL, page=PAGE, path=IMAGE,
             sha256=sha256(data).hexdigest(), bytes=len(data), headers=headers,
             freeze=freeze, attempt=attempt, expected_dimensions=DIMENSIONS))
        success = True
    except BaseException as exc:
        error = dict(type=type(exc).__name__, message=str(exc))
        retry = not data and isinstance(exc, (urllib.error.URLError, TimeoutError, ConnectionError)) and not isinstance(exc, urllib.error.HTTPError)
        if data:
            with (ROOT / (prefix + "_original_partial.bin")).open("xb") as stream:
                stream.write(data)
    receipt = dict(success=success, retry_eligible=bool(retry), bytes_read=len(data),
                   sha256=sha256(data).hexdigest(), seconds=time.monotonic()-start,
                   headers=headers, error=error)
    save(prefix + "_result.json", receipt)
    assert success, receipt
    return receipt


def physical(mode, args):
    from PIL import Image
    source = load(OUT + "/source_received.json")
    review = load(OUT + "/received_history_review.json")
    assert review["physical_access_ready"] and review["sha256"] == source["sha256"]
    assert digest(IMAGE) == source["sha256"]
    with Image.open(ROOT / IMAGE) as image:
        assert image.format == "JPEG" and image.size == DIMENSIONS
        image = image.convert("RGB")
        if mode == "navigation":
            path = OUT + "/physical/navigation.png"
            assert not (ROOT / path).exists()
            (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
            image.resize((1800, round(image.height * 1800 / image.width)),
                         Image.Resampling.LANCZOS).save(ROOT / path)
            save(OUT + "/physical/navigation_receipt.json", dict(
                path=path, sha256=digest(path), source_sha256=source["sha256"],
                navigation_derivative=True, view_budget_consumed=1))
        else:
            locus, top, bottom = args[0], int(args[1]), int(args[2])
            assert locus in load(OUT + "/producer_panel.json")["lines"]
            previous = list((ROOT / OUT / "physical").glob("strip_*_receipt.json"))
            assert len(previous) < 3
            assert not any(load(p.relative_to(ROOT).as_posix())["locus"] == locus for p in previous)
            assert 0 <= top < bottom <= DIMENSIONS[1] and bottom - top <= 240
            number = len(previous) + 1
            path = OUT + f"/physical/strip_{number:02d}.png"
            image.crop((0, top, DIMENSIONS[0], bottom)).save(ROOT / path)
            save(OUT + f"/physical/strip_{number:02d}_receipt.json", dict(
                path=path, sha256=digest(path), source_sha256=source["sha256"],
                locus=locus, box=[0, top, DIMENSIONS[0], bottom], view_budget_consumed=1))
    return path


def measure(directory=OUT):
    source = load(directory + "/source_received.json")
    panel = load(directory + "/producer_panel.json")
    path = directory + "/physical/observations.json"
    observations = load(path)
    assert observations["source_sha256"] == source["sha256"]
    assert set(observations["targets"]) == {target["id"] for target in panel["targets"]}
    for target in panel["targets"]:
        expected = dict(left=target.get("left"), right=target.get("right"))
        expected.update({f"space{i+1}": cut for i, cut in enumerate(target.get("space_controls", []))})
        expected.update({f"within{i+1}": cut for i, cut in enumerate(target.get("within_controls", []))})
        for kind, item in observations["targets"][target["id"]].items():
            if kind == "notes" or item["status"] != "MEASURED":
                continue
            assert target["status"] == "READY" and item["offset"] == expected[kind]
            number = item["strip_number"]
            assert type(number) is int and 1 <= number <= 3
            receipt = load(directory + f"/physical/strip_{number:02d}_receipt.json")
            assert receipt["locus"] == target["locus"]
            assert receipt["source_sha256"] == source["sha256"]
            assert digest(receipt["path"]) == receipt["sha256"]
            top, bottom = item["row_band"]
            assert type(top) is int and type(bottom) is int
            assert receipt["box"][1] <= top < bottom <= receipt["box"][3]
    result = assess(panel, observations)
    result.update(source_sha256=source["sha256"], observations_sha256=digest(path))
    save(directory + "/physical/measurement_result.json", result)
    return result


def main():
    args = sys.argv[1:]
    if args[0] == "measure":
        print(json.dumps(measure()))
        return
    if args[0] == "physical":
        print(physical(args[1], args[2:]))
        return
    freeze = args[args.index("--freeze-commit") + 1]
    check_freeze(freeze)
    if args[0] == "preflight":
        print("PREFLIGHT_PASS")
    elif args[0] in ("producer", "auditor"):
        if args[0] == "auditor":
            receipt = load(OUT + "/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["freeze"] == freeze
            assert all(digest(path) == expected for path, expected in receipt["outputs"].items())
        print(json.dumps(text_phase(args[0] == "auditor", freeze)))
    elif args[0] == "capture":
        print(json.dumps(capture(int(args[1]), freeze)))
    else:
        raise ValueError("Unknown phase")


if __name__ == "__main__":
    main()
