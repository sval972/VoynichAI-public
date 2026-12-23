"""Frozen calibrated generation control on readable historical frames."""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import readable_hurdle_study as study
from tools import E2227 as io

files, write, load, compare, read_archive = io.files, io.write, io.load, io.compare, io.read_archive
SOURCE = dict(io.TRAIN_SOURCES)
OWNED_SOURCE = dict(io.OWNED_TRAIN)
OWNED_LAYOUT = io.LAYOUT
OUT, REG = "results/E2229", "data/metadata/E2229_registration.json"
CODE = "tools/E2229.py"
PROTOCOL = "experiments/E2229_READABLE_HURDLE_PROTOCOL.md"
HARD_SECONDS = 18000
MAIN_BYTES, TABLE_BYTES = 64*1024**2, 64*1024**2
GENERATION_BYTES, PACKAGE_BYTES = 64*1024**2, 512*1024**2


def run_once(sources, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    assert len(sources) == 2 and not (ROOT/out/(phase+"_started.json")).exists()
    started, peak, consumed = time.monotonic(), 0, []
    outputs = {}
    model_packet = None
    generation_size = 0
    write(out+"/"+phase+"_started.json", dict(freeze_commit=freeze, owned=owned,
                                              role="HISTORICAL_PAIRED_FRAMES_AND_FROZEN_MODEL_DEFINITIONS"))
    def budget():
        nonlocal peak
        peak = max(peak, files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-started < HARD_SECONDS, "time or memory cap"
    try:
        with (ROOT/out/(phase+"_source_journal.jsonl")).open("xb") as journal, (
                ROOT/out/(phase+"_progress.jsonl")).open("xb") as progress:
            def checkpoint(row):
                progress.write(files.encode(row))
                progress.flush()
                assert progress.tell() < 5*1024**2
                budget()
            parameters = []
            for path, digest in sources.items():
                assert path not in consumed
                journal.write(files.encode(dict(path=path, sha256=digest,
                                                 role="OWNED_INVENTED" if owned else "DERIVED_E2225_READABLE_HISTORICAL")))
                journal.flush()
                consumed.append(path)
                parameters.append(read_archive(path, digest, 64*1024**2))
                budget()
            def seal(packet):
                nonlocal model_packet
                assert model_packet is None and len(files.encode(packet)) < TABLE_BYTES
                model_packet = packet
                path = out+"/"+phase+"_models.json.gz"
                write(path, packet, True)
                outputs[path] = files.digest(ROOT/path)
                if audit:
                    receipt = load(out+"/producer_model_seal.json")
                    candidate = out+"/producer_models.json.gz"
                    assert receipt["freeze_commit"] == freeze and receipt["sources"] == sources
                    assert receipt["outputs"] == {candidate:files.digest(ROOT/candidate)}
                    assert compare(read_archive(candidate, receipt["outputs"][candidate], TABLE_BYTES), packet)[0] < 1e-8
                write(out+"/"+phase+"_model_seal.json", dict(
                    freeze_commit=freeze, sources=sources, outputs={path:outputs[path]},
                    all_reserve_fits_before_held_forecast=True, new_event_intercepts=20, new_vocabulary_intercepts=10))
                checkpoint(dict(stage="ALL_RESERVE_FITS_SEALED", new_event_intercepts=20, new_vocabulary_intercepts=10))
            def save_generation(view, group, strings):
                nonlocal generation_size
                data = files.encode(strings)
                generation_size += len(data)
                assert generation_size < GENERATION_BYTES
                key = view+"/"+sha256(group.encode("utf-8")).hexdigest()
                path = out+"/generation/"+phase+"/"+key+".json.gz"
                write(path, strings, True)
                outputs[path] = files.digest(ROOT/path)
                return dict(key=key, sha256=outputs[path])
            result = study.evaluate(*parameters, audit, owned, budget,
                                    checkpoint, seal, save_generation)
        assert model_packet is not None and len(files.encode(result)) < MAIN_BYTES
        output = out+("/auditor_candidate.json.gz" if audit else "/producer.json.gz")
        write(output, result, True)
        outputs[output] = files.digest(ROOT/output)
        receipt = dict(status="CANDIDATE_UNVERIFIED" if audit else "COMPLETE",
                       freeze_commit=freeze, outcome=result["outcome"], sources_consumed=consumed,
                       outputs=outputs, seconds=time.monotonic()-started, peak_working_set_bytes=peak,
                       generated_uncompressed_bytes=generation_size)
        if audit:
            write(out+"/auditor_candidate.json", receipt)
            p = load(out+"/producer_complete.json")
            assert p["status"] == "COMPLETE" and p["freeze_commit"] == freeze and p["sources_consumed"] == consumed
            assert all(files.digest(ROOT/path) == digest for path, digest in p["outputs"].items())
            maximum = compare(read_archive(out+"/producer.json.gz", p["outputs"][out+"/producer.json.gz"], MAIN_BYTES), result)
            maximum = compare(read_archive(out+"/producer_models.json.gz", p["outputs"][out+"/producer_models.json.gz"], TABLE_BYTES),
                              model_packet, "models", maximum)
            receipt.update(status="AUDIT_PASS", maximum_audit_delta=maximum)
        assert sum(path.stat().st_size for path in (ROOT/out).rglob("*") if path.is_file()) < PACKAGE_BYTES
        budget()
        receipt.update(seconds=time.monotonic()-started, peak_working_set_bytes=peak)
        write(out+"/"+phase+"_complete.json", receipt)
        return receipt
    except BaseException as error:
        import traceback
        write(out+"/"+phase+"_original_failure.json", dict(
            error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc(),
            sources_consumed=consumed, seconds=time.monotonic()-started, peak_working_set_bytes=peak))
        raise


def main():
    freeze = sys.argv[sys.argv.index("--freeze-commit")+1]
    reg = load(REG)
    assert reg["sources"] == SOURCE and not set(SOURCE) & set(reg["bindings"])
    assert all(files.digest(ROOT/path) == digest for path,digest in reg["bindings"].items())
    assert load(reg["qualification"])["status"] == "PASS"
    assert subprocess.check_output(["git","rev-parse","HEAD"], cwd=ROOT, text=True).strip() == freeze
    for path in (REG,CODE,PROTOCOL):
        assert sha256(subprocess.check_output(["git","show",freeze+":"+path], cwd=ROOT)).hexdigest() == files.digest(ROOT/path)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    audit = "--audit" in sys.argv
    assert not any((ROOT/OUT/(phase+"_original_failure.json")).exists() for phase in ("producer","auditor"))
    if audit:
        p = load(OUT+"/producer_complete.json")
        assert p["status"] == "COMPLETE" and p["freeze_commit"] == freeze
        assert all(files.digest(ROOT/path) == digest for path,digest in p["outputs"].items())
    print(json.dumps(run_once(SOURCE,OUT,audit,freeze)))


if __name__ == "__main__":
    main()
