"""Qualify a whole-row redesign while preserving the closed short-window result."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2214 as run
from tools.E2213_verify import verify

base = run.base
OUT = "results/E2214/preparation/recovery1"


def fixture():
    _, folds = base.schema.markers.aligned.edit.coverage.setup.layout_metadata()
    archive = dict(protected_access=False, source_role="DERIVED_E2208_ALL_TRAIN_FRAMES",
                   word_columns=base.COLUMNS, all_segmentations_allowed=True,
                   palette_sha256=base.PALETTE_SHA, views={})
    for view in base.VIEWS:
        rows, entries, donors = [], [], []
        for line in range(1, 28):
            words = ["ao", "ko", "da", "so", "to", "bo", "lo", "mo", "no", "po"]
            target_position = {1: 1, 2: 8, 3: 0}.get(line)
            locus = f"f105v.{line}"
            rows.append(dict(page="f105v", group="f105", locus=locus, start=line,
                             fold=folds["f105"], text=" ".join(words),
                             source_word_indices=list(range(1, 11))))
            for position, word in enumerate(words):
                target = position == target_position
                entries.append(["f105v", locus, position+1, word, target, position == 9,
                                None, 0., .1])
                donors.append(None if target else "ao")
        archive["views"][view] = dict(frames=rows, ledger={"f105": dict(
            word_rows=entries, unit_donors=donors)})
    packet = base.load(base.PALETTE)
    palettes = [set(packet["palettes"][view]) for view in ("ZL", "IT")]
    prior = base.project(archive, palettes)
    assert prior == base.project(archive, palettes, True)
    assert prior["outcome"] == "UNASSESSABLE_SELECTION"
    assert [target["status"] for target in prior["targets"]] == [
        "MISSING_CONTROLS", "MISSING_CONTROLS", "MISSING_FLANK"]
    return prior


def observations(panel, close=False):
    targets = {}
    for number, target in enumerate(panel["targets"], 1):
        values = {}
        for kind in ("left", "right", "space1", "space2", "within1", "within2"):
            if target["status"] != "READY":
                values[kind] = dict(status="UNLOCATED")
                continue
            gap = 20 if kind.startswith("space") or (kind in ("left", "right") and not close) else 2
            offset = (target[kind] if kind in ("left", "right") else
                      target["space_controls"][int(kind[-1])-1] if kind.startswith("space") else
                      target["within_controls"][int(kind[-1])-1])
            values[kind] = dict(status="MEASURED", left_right_edge=[10, 10],
                                right_left_edge=[11+gap, 11+gap], offset=offset,
                                strip_number=number, row_band=[100, 110])
        values["notes"] = "Owned invented intervals."
        targets[target["id"]] = values
    return dict(source_sha256="0"*64, targets=targets)


def main():
    start = time.monotonic()
    base.save(OUT+"/started.json", dict(actual_source_reads=0, manuscript_pixels=0))
    prior = fixture()
    result = run.project(prior)
    assert result == run.project(prior, True)
    assert [target["status"] for target in result["targets"]] == ["READY", "READY", "MISSING_FLANK"]
    assert base.assess(result, observations(result))["outcome"] == "OBSERVED_DELIMITED_COUNTEREXAMPLE"
    assert base.assess(result, observations(result, True))["outcome"] == "OPEN_OR_MIXED_BOUNDARIES"
    missing = observations(result)
    for row in missing["targets"].values():
        for kind in ("left", "right", "space1", "space2", "within1", "within2"):
            row[kind] = dict(status="UNLOCATED")
    assert base.assess(result, missing)["outcome"] == "UNASSESSABLE_PHYSICAL_PANEL"
    bad = deepcopy(prior)
    bad["role"] = "PROTECTED"
    try:
        run.project(bad)
    except AssertionError:
        pass
    else:
        raise AssertionError("Wrong role accepted")
    source = OUT+"/invented_prior_panel.json"
    base.save(source, prior)
    source_sha = base.digest(source)
    p = run.text_phase(False, "0"*40, OUT, source, source_sha)
    a = run.text_phase(True, "0"*40, OUT, source, source_sha)
    assert p["outcome"] == a["outcome"] == "PANEL_READY"
    verify(OUT, full_rows=True)

    # The short-window default still reproduces its earlier owned output.
    old_path = "results/E2213/preparation/final_guarded/positive_panel.json"
    old = base.load(old_path)
    packet = base.load(base.PALETTE)
    palettes = [set(packet["palettes"][view]) for view in ("ZL", "IT")]
    assert base.project(old["selection_projection"], palettes) == old
    assert base.project(old["selection_projection"], palettes, True) == old

    from PIL import Image
    owned_root = ROOT/OUT/"image_owned"
    owned_root.mkdir()
    target = owned_root/base.PALETTE
    target.parent.mkdir(parents=True)
    shutil.copyfile(ROOT/base.PALETTE, target)
    with patch.object(base, "ROOT", owned_root):
        image_path = owned_root/run.IMAGE
        image_path.parent.mkdir(parents=True)
        Image.new("RGB", base.DIMENSIONS, "white").save(image_path, format="JPEG")
        received = dict(path=run.IMAGE, sha256=base.digest(run.IMAGE))
        base.save(run.OUT+"/source_received.json", received)
        base.save(run.OUT+"/received_history_review.json",
                  dict(sha256=received["sha256"], physical_access_ready=True))
        for phase, status in (("producer", "COMPLETE"), ("auditor", "AUDIT_PASS")):
            path = run.OUT+f"/{phase}_panel.json"
            base.save(path, result)
            base.save(run.OUT+f"/{phase}_complete.json", dict(status=status, freeze="0"*40,
                      outputs={path: base.digest(path)}, role="OWNED_IMAGE_FIXTURE"))
        base.physical("navigation", [])
        for line in (1, 2):
            base.physical("strip", [f"f105v.{line}", "90", "130"])
        observed = observations(result)
        observed["source_sha256"] = received["sha256"]
        base.save(run.OUT+"/physical/observations.json", observed)
        assert base.measure(run.OUT)["outcome"] == "OBSERVED_DELIMITED_COUNTEREXAMPLE"
        verify(run.OUT, True, full_rows=True)
    proof = dict(status="PASS", seconds=time.monotonic()-start,
                 actual_source_reads=0, manuscript_pixels=0,
                 projected_frames=54, frozen_cases=3, ready_cases=2,
                 missing_flank_preserved=True, original_short_window_default_preserved=True,
                 producer=p, auditor=a, physical_arithmetic_gaps=12,
                 reused_capture_qualification="results/E2213/preparation/final_guarded/qualification.json")
    base.save(OUT+"/qualification.json", proof)
    print(json.dumps(proof))


if __name__ == "__main__":
    try:
        main()
    except BaseException as error:
        import traceback
        base.save(OUT+"/original_failure.json",
                  dict(type=type(error).__name__, error=str(error), traceback=traceback.format_exc()))
        raise
