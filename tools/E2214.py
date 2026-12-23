"""A new full-row control study on the emitted, fixed E2213 TRAIN cases."""
from pathlib import Path
from hashlib import sha256
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2213 as base

OUT = "results/E2214"
REG = "data/metadata/E2214_registration.json"
PROTOCOL = "experiments/E2214_FULL_ROW_BOUNDARIES_PROTOCOL.md"
SOURCE = "results/E2213/producer_panel.json"
SOURCE_SHA = "ca58346b894a3c91144401fc1ac1b021728d4dccaa0039ec1ddb033abe082458"
IMAGE = "data/images/E2214_f105v_1006259_original.jpg"

# Reuse the pure custody/capture/render/interval functions under this new scope.
# The closed E2213 workers are never invoked.
base.OUT = OUT
base.REG = REG
base.PROTOCOL = PROTOCOL
base.SOURCE = SOURCE
base.SOURCE_SHA = SOURCE_SHA
base.IMAGE = IMAGE


def project(prior, audit=False):
    assert prior["role"] == "DERIVED_E2210_TRAIN_F105V_BOUNDARY_PANEL"
    assert prior["outcome"] == "UNASSESSABLE_SELECTION"
    archive = prior["selection_projection"]
    split, folds = base.schema.markers.aligned.edit.coverage.setup.layout_metadata()
    for view in base.VIEWS:
        for row in archive["views"][view]["frames"]:
            assert row["group"] == "f105" and row["page"] == "f105v"
            assert split[row["group"]]["split"] == "train"
            assert row["page"] in split[row["group"]]["pages"]
            assert row["fold"] == folds[row["group"]]
    assert base.digest(base.PALETTE) == base.PALETTE_SHA
    packet = base.load(base.PALETTE)
    palettes = [set(packet["palettes"][view]) for view in ("ZL", "IT")]
    result = base.project(archive, palettes, audit, full_rows=True)
    old = [(t["id"], t["locus"], t["source_word_index"], t["word"]) for t in prior["targets"]]
    new = [(t["id"], t["locus"], t["source_word_index"], t["word"]) for t in result["targets"]]
    assert old == new
    result.update(role="DERIVED_E2213_FIXED_TRAIN_FULL_ROW_BOUNDARY_PANEL",
                  input_panel_role=prior["role"], full_rows=True,
                  post_outcome_control_design=True, original_short_window_outcome=prior["outcome"])
    return result


def text_phase(audit, freeze, directory=OUT, source=SOURCE, expected=SOURCE_SHA):
    phase = "auditor" if audit else "producer"
    base.save(directory+f"/{phase}_started.json", dict(freeze=freeze))
    base.save(directory+f"/{phase}_source_journal.json",
              dict(source=source, sha256=expected, role="DERIVED_E2213_FIXED_TRAIN_CASES"))
    begin = time.monotonic()
    try:
        blob = (ROOT/source).read_bytes()
        assert len(blob) < 1024**2 and sha256(blob).hexdigest() == expected
        result = project(json.loads(blob), audit)
        if audit:
            assert result == base.load(directory+"/producer_panel.json")
        output = directory+f"/{phase}_panel.json"
        base.save(output, result)
        peak = base.schema.page.working_set()
        assert peak < 768*1024**2 and time.monotonic()-begin < 30
        assert len(base.encoded(result)) < 1024**2
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", freeze=freeze,
                       seconds=time.monotonic()-begin, peak_working_set_bytes=peak,
                       outcome=result["outcome"], source_passes_consumed=1,
                       outputs={output: base.digest(output)})
        base.save(directory+f"/{phase}_complete.json", receipt)
        return receipt
    except BaseException as error:
        base.save(directory+f"/{phase}_original_failure.json",
                  dict(type=type(error).__name__, error=str(error), source_pass_consumed=1))
        raise


def main():
    args = sys.argv[1:]
    if args[0] == "physical":
        print(base.physical(args[1], args[2:]))
        return
    if args[0] == "measure":
        print(json.dumps(base.measure(OUT)))
        return
    freeze = args[args.index("--freeze-commit")+1]
    base.check_freeze(freeze)
    if args[0] == "preflight":
        print("PREFLIGHT_PASS")
    elif args[0] in ("producer", "auditor"):
        if args[0] == "auditor":
            receipt = base.load(OUT+"/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["freeze"] == freeze
            assert all(base.digest(path) == expected for path, expected in receipt["outputs"].items())
        print(json.dumps(text_phase(args[0] == "auditor", freeze)))
    elif args[0] == "capture":
        print(json.dumps(base.capture(int(args[1]), freeze)))
    else:
        raise ValueError("Unknown phase")


if __name__ == "__main__":
    main()
