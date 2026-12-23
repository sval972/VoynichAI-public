"""Qualify fixed boundary selection, interval decisions and complete owned paths."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import gzip
import json
import shutil
import sys
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2213 as run

DIRECTORY = "results/E2213/preparation/final_guarded"


def fixture():
    archive = dict(protected_access=False, source_role="DERIVED_E2208_ALL_TRAIN_FRAMES",
                   word_columns=run.COLUMNS, all_segmentations_allowed=True,
                   palette_sha256=run.PALETTE_SHA, views={})
    for view in run.VIEWS:
        frames, entries, donors = [], [], []
        for line in range(1, 4):
            words = ["ao", "ko", "da", "so", "to"]
            locus = f"f105v.{line}"
            frames.append(dict(page="f105v", group="f105", locus=locus, start=line,
                               fold=0, text=" ".join(words), source_word_indices=list(range(1, 6))))
            for index, word in enumerate(words, 1):
                entries.append(["f105v", locus, index, word, index == 3, index == 5,
                                None, 0., .1])
                donors.append(None if index == 3 else "ao")
        archive["views"][view] = dict(frames=frames, ledger={"f105": dict(
            word_rows=entries, unit_donors=donors)})
    return archive


def observation(panel, kind):
    measured = {}
    for target in panel["targets"]:
        values = {}
        for name in ("left", "right", "space1", "space2", "within1", "within2"):
            gap = 20 if name.startswith("space") or (name in ("left", "right") and kind == "space") else 2
            values[name] = dict(status="MEASURED", left_right_edge=[10, 10],
                                right_left_edge=[11+gap, 11+gap],
                                row_band=[100, 110], strip_number=int(target["id"][1:]),
                                offset=(target[name] if name in ("left", "right") else
                                        target["space_controls"][int(name[-1])-1] if name.startswith("space") else
                                        target["within_controls"][int(name[-1])-1]))
        values["notes"] = "Owned known-answer gap intervals."
        measured[target["id"]] = values
    return dict(source_sha256="1"*64, targets=measured)


def main():
    start = time.monotonic()
    run.save(DIRECTORY + "/started.json", dict(actual_payload_reads=0, manuscript_pixels=0))
    source = fixture()
    palettes = [{"ch", "ee", "iin"}] * 2
    producer = run.project(source, palettes)
    assert producer == run.project(source, palettes, True)
    assert producer["outcome"] == "PANEL_READY"
    assert len(producer["targets"]) == 3
    controls = 0
    for word in ("abc", "cheedy", "iin", "qocheedy", "aaaa"):
        assert run.forced_cuts(word, palettes) == run.forced_cuts(word, palettes, True)
        controls += 1
    for mutation in ("role", "protected", "columns", "palette"):
        bad = deepcopy(source)
        if mutation == "role":
            bad["source_role"] = "PROTECTED"
        elif mutation == "protected":
            bad["protected_access"] = True
        elif mutation == "columns":
            bad["word_columns"] = []
        else:
            bad["palette_sha256"] = "0"*64
        try:
            run.project(bad, palettes)
        except AssertionError:
            pass
        else:
            raise AssertionError("Source-role/schema guard failed")
    bad = deepcopy(source)
    bad["views"]["IT_EVA"]["frames"][0]["text"] = "bo ko da so to"
    bad["views"]["IT_EVA"]["ledger"]["f105"]["word_rows"][0][3] = "bo"
    assert run.project(bad, palettes)["targets"][0]["status"] == "CONTEXT_DISAGREEMENT"
    sparse = deepcopy(source)
    sparse["views"]["IT_EVA"]["ledger"]["f105"]["unit_donors"] = ["ao"] * 15
    assert run.project(sparse, palettes)["outcome"] == "UNASSESSABLE_SELECTION"
    cases = {}
    for name, expected in (("space", "OBSERVED_DELIMITED_COUNTEREXAMPLE"),
                           ("close", "ALL_SELECTED_HAVE_CLOSE_SEAM")):
        observed = observation(producer, name)
        result = run.assess(producer, observed)
        assert result["outcome"] == expected
        cases[name] = result
    observed = observation(producer, "space")
    for row in observed["targets"].values():
        for name in ("left", "right", "space1", "space2", "within1", "within2"):
            row[name] = dict(status="UNLOCATED")
    assert run.assess(producer, observed)["outcome"] == "UNASSESSABLE_PHYSICAL_PANEL"
    mixed = observation(producer, "close")
    mixed["targets"]["T1"]["left"]["right_left_edge"] = [24, 24]
    mixed["targets"]["T1"]["right"]["right_left_edge"] = [24, 24]
    assert run.assess(producer, mixed)["outcome"] == "OPEN_OR_MIXED_BOUNDARIES"
    interval_cases = 0
    for low in range(6):
        for high in range(low, 6):
            for right_low in range(high, 9):
                for right_high in range(right_low, 9):
                    record = dict(left_right_edge=[low, high], right_left_edge=[right_low, right_high])
                    exact = [max(0, b-a-1) for a in range(low, high+1)
                             for b in range(right_low, right_high+1)]
                    assert run.blank_interval(record) == [min(exact), max(exact)]
                    interval_cases += 1
    assert run.classify([20, 20], [[19, 21], [19, 21]], [[1, 3], [1, 3]]) == "SPACE_LIKE"
    assert run.classify([2, 2], [[19, 21], [19, 21]], [[1, 3], [1, 3]]) == "WITHIN_WORD_LIKE"
    assert run.classify([12, 12], [[19, 21], [19, 21]], [[1, 3], [1, 3]]) == "OVERLAP_OR_OPEN"
    assert run.classify([20, 20], [[3, 5], [3, 5]], [[1, 3], [1, 3]]) == "UNSEPARATED_CONTROLS"

    # Full-volume input/phase/finalizer rehearsal on original invented material.
    prior = "results/E2210/owned/1795086982970376300/producer.json.gz"
    expected = "610c67530e7eac0997329eb2fe3d05c65318846583eff39e08d176f73d1f056d"
    layout = "results/E2210/owned/1795086982970376300/invented_layout.json"
    assert run.digest(prior) == expected
    directory = DIRECTORY + "/full_owned"
    destination = ROOT / directory
    destination.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(ROOT / prior, destination / "invented_prior.json.gz")
    shutil.copyfile(ROOT / layout, destination / "invented_layout.json")
    p = run.text_phase(False, "0"*40, directory, directory+"/invented_prior.json.gz", expected, True)
    a = run.text_phase(True, "0"*40, directory, directory+"/invented_prior.json.gz", expected, True)
    assert a["status"] == "AUDIT_PASS"
    positive = run.read_archive(prior, expected)
    for view in run.VIEWS:
        records = positive["views"][view]["frames"]
        members = [row for row in records if row["group"] == "f105"]
        chosen = [row for row in members if len(row["text"].split(" ")) >= 5][:3]
        assert len(chosen) == 3
        rest = [row for row in members if row not in chosen]
        entries, donors = [], []
        for ri, row in enumerate(chosen + rest):
            words = row["text"].split(" ")
            if ri < 3:
                words[:5] = ["ao", "ko", "da", "so", "to"]
            row.update(page="f105v", locus=f"f105v.{1000+ri}",
                       text=" ".join(words), source_word_indices=list(range(1, len(words)+1)))
            for index, word in enumerate(words, 1):
                target = ri < 3 and index == 3
                entries.append(["f105v", row["locus"], index, word, target,
                                index == len(words), None, 0., .1])
                donors.append(None if target else "ao")
        records.sort(key=lambda row: (row["page"], row["start"], row["locus"]))
        positive["views"][view]["ledger"]["f105"] = dict(word_rows=entries, unit_donors=donors)
    directory_positive = DIRECTORY + "/full_owned_positive"
    destination_positive = ROOT / directory_positive
    destination_positive.mkdir()
    shutil.copyfile(ROOT / layout, destination_positive / "invented_layout.json")
    packed_positive = gzip.compress(run.encoded(positive), mtime=0)
    with (destination_positive / "invented_prior.json.gz").open("xb") as stream:
        stream.write(packed_positive)
    positive_sha = sha256(packed_positive).hexdigest()
    positive_p = run.text_phase(False, "0"*40, directory_positive,
                                directory_positive+"/invented_prior.json.gz", positive_sha, True)
    positive_a = run.text_phase(True, "0"*40, directory_positive,
                                directory_positive+"/invented_prior.json.gz", positive_sha, True)
    assert positive_a["outcome"] == "PANEL_READY"
    run.save(DIRECTORY + "/positive_panel.json", producer)
    run.save(DIRECTORY + "/decision_cases.json", cases)

    # Exercise physical rendering and measurement against an owned image.
    from PIL import Image, ImageDraw
    fake_root = ROOT / DIRECTORY / "image_owned"
    fake_root.mkdir()
    with patch.object(run, "ROOT", fake_root):
        original = fake_root / run.IMAGE
        original.parent.mkdir(parents=True)
        image = Image.new("RGB", run.DIMENSIONS, "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((10, 100, 30, 110), fill="black")
        image.save(original, format="JPEG")
        received = dict(sha256=run.digest(run.IMAGE), path=run.IMAGE)
        run.save(run.OUT+"/source_received.json", received)
        run.save(run.OUT+"/received_history_review.json", dict(
            sha256=received["sha256"], physical_access_ready=True))
        run.save(run.OUT+"/producer_panel.json", producer)
        run.physical("navigation", [])
        for i in range(1, 4):
            run.physical("strip", [f"f105v.{i}", "90", "130"])
        observed = observation(producer, "space")
        observed["source_sha256"] = received["sha256"]
        run.save(run.OUT+"/physical/observations.json", observed)
        assert run.measure()["outcome"] == "OBSERVED_DELIMITED_COUNTEREXAMPLE"

    # Simulated HTTP execution exercises success, refusal, partials and the exact retry.
    image_bytes = (fake_root / run.IMAGE).read_bytes()
    class Response:
        def __init__(self, partial=False):
            self.headers = {"Content-Length": str(len(image_bytes))}
            self.offset = 0
            self.partial = partial
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def geturl(self):
            return run.URL
        def read(self, size):
            if self.partial and self.offset:
                raise TimeoutError("Owned partial transport failure")
            block = image_bytes[self.offset:self.offset+size]
            self.offset += len(block)
            return block
    capture_cases = 0
    for scenario in ("success", "zero_transport", "http", "partial"):
        capture_root = ROOT / DIRECTORY / ("capture_" + scenario)
        capture_root.mkdir()
        with patch.object(run, "ROOT", capture_root), patch.object(run, "check_freeze", lambda freeze: None):
            run.save(run.OUT+"/auditor_complete.json", dict(status="AUDIT_PASS", outcome="PANEL_READY", freeze="0"*40))
            run.save(run.OUT+"/selection_verification.json", dict(status="PASS"))
            class Builder:
                def open(self, request, timeout):
                    if scenario == "zero_transport":
                        raise run.urllib.error.URLError("Owned zero-byte failure")
                    if scenario == "http":
                        raise run.urllib.error.HTTPError(run.URL, 403, "Owned refusal", {}, None)
                    return Response(scenario == "partial")
            with patch.object(run.urllib.request, "build_opener", lambda *args: Builder()):
                try:
                    run.capture(1, "0"*40)
                except AssertionError:
                    assert scenario != "success"
                else:
                    assert scenario == "success"
            receipt = run.load(run.OUT+"/requests/attempt1_result.json")
            assert receipt["success"] == (scenario == "success")
            assert receipt["retry_eligible"] == (scenario == "zero_transport")
            if scenario == "zero_transport":
                class GoodBuilder:
                    def open(self, request, timeout):
                        return Response()
                with patch.object(run.urllib.request, "build_opener", lambda *args: GoodBuilder()):
                    assert run.capture(2, "0"*40)["success"]
            capture_cases += 1

    result = dict(status="PASS", seconds=time.monotonic()-start, actual_payload_reads=0,
                  mocked_capture_cases=capture_cases,
                  manuscript_pixels=0, role_guards=4, forced_cut_cases=controls,
                  exact_interval_cases=interval_cases, root_branches=4,
                  full_owned_producer=p, full_owned_auditor=a,
                  full_positive_producer=positive_p, full_positive_auditor=positive_a,
                  complete_owned_image_and_measurement=True)
    run.save(DIRECTORY + "/qualification.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    try:
        main()
    except BaseException as error:
        import traceback
        run.save(DIRECTORY + "/original_failure.json", dict(type=type(error).__name__, error=str(error), traceback=traceback.format_exc()))
        raise
