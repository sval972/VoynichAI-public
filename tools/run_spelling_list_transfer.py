"""Frozen spelling lists against width- and direction-matched controls on reused VAL."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import dictionary_transport as science, spelling_list_transfer as study
from tools import all_fit_near_scope as scope
from tools.prepare_unit_edit_reference import working_set
from tools.profile_cell_runner import install_guard, resolved

PREP = "results/preparation/20261123_spelling_list_transfer"
GRANT = "data/metadata/standing_reused_EVA_VAL_authority_20261031.json"
SPLIT = "data/metadata/folio_split.json"
MAP = "results/E2253/producer_output.json.gz"
MAP_SHA = "a401d37127db18dcd87574804632d99e238a629b2f32603092b568ac2e3a722f"
VIEWS = scope.VIEWS
GEOMETRY = {"ZL_EVA": (307, 2022, 10962), "IT_EVA": (702, 5130, 26562)}


def save(path, row):
    with path.open("x", encoding="utf8") as f:
        json.dump(row, f, indent=2, sort_keys=True)


def run(phase, spec_path, freeze):
    start = time.monotonic()
    spec_raw = resolved(spec_path).read_bytes()
    spec = json.loads(spec_raw)
    owned = spec["owned"]
    if owned:
        assert spec_path in [PREP+"/"+t+"/spec.json" for t in ("favored","adverse","forced")]
        assert freeze=="invented"
        base=spec_path.rsplit("/",1)[0]
    else:
        assert spec_path=="data/metadata/E2254_registration.json"
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        assert subprocess.check_output(["git","show",freeze+":"+spec_path])==spec_raw
    if owned:
        assert spec["out"] == base + "/qualification"
        assert spec["grant"] == base + "/grant.json" and spec["split"] == base + "/split.json"
        assert spec["map"] == base + "/map.json.gz" and spec["map_sha256"] != MAP_SHA
        assert set(spec["sources"]) == {base + "/" + v + ".gz" for v in VIEWS}
    else:
        assert spec["out"] == "results/E2254" and spec["grant"] == GRANT and spec["split"] == SPLIT
        assert spec["application"] == "data/metadata/E2254_standing_authority_application.json"
        assert spec["map"] == MAP and spec["map_sha256"] == MAP_SHA
        assert spec["sources"] == scope.SOURCES
    paths = {v: next(k for k in spec["sources"] if v in k) for v in VIEWS}
    assert len(set(paths.values())) == 2
    assert not (set(paths.values()) | {spec["map"]}) & set(spec["bindings"])
    assert {spec["grant"], spec["split"]} <= set(spec["bindings"])
    directory = resolved(spec["out"])
    admitted, hashing = set(), set()
    install_guard(spec_path, directory, admitted, hashing)
    for path, digest in spec["bindings"].items():
        file = resolved(path)
        hashing.add(file)
        assert hashlib.sha256(file.read_bytes()).hexdigest() == digest, path
        hashing.remove(file)
    assert not list(directory.glob("*failure.json"))
    parent = None
    if phase == "auditor":
        parent = json.loads((directory/"producer_receipt.json").read_bytes())
        assert parent["freeze"] == freeze and parent["status"] == "PASS"
    save(directory/(phase+"_started.json"), dict(phase=phase, freeze=freeze))
    admissions = []
    peak = 0

    def budget():
        nonlocal peak
        peak = max(peak, working_set())
        assert peak < 512 * 1024**2 and time.monotonic() - start < 120

    try:
        with (directory/(phase+"_admissions.jsonl")).open("x", encoding="utf8") as journal, (
                directory/(phase+"_progress.jsonl")).open("x", encoding="utf8") as progress:
            def read(path, digest, role):
                assert path not in admissions
                admissions.append(path)
                journal.write(json.dumps(dict(path=path, role=role, sha256=digest))+"\n")
                journal.flush()
                file = resolved(path)
                admitted.add(file)
                try:
                    raw = file.read_bytes()
                finally:
                    admitted.remove(file)
                assert hashlib.sha256(raw).hexdigest() == digest
                return raw

            def checkpoint(view, stage):
                progress.write(json.dumps(dict(view=view, stage=stage))+"\n")
                progress.flush()
                budget()

            def metadata(path):
                return json.loads(read(path, spec["bindings"][path], "ROLE_METADATA"))

            grant = metadata(spec["grant"])
            split = metadata(spec["split"])
            if not owned:
                application = metadata(spec["application"])
                scope.authority(application, grant)
                assert application["status"] == "APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY"
                assert application["standing_grant_sha256"] == spec["bindings"][GRANT]
                assert application["not_a_new_human_reply"] is True
            assert len(grant["groups"]) == 17 and len(grant["pages"]) == 34
            if not owned:
                scope.authority(spec, grant)
            packet=json.loads(gzip.decompress(read(spec["map"],spec["map_sha256"],"INVENTED_PARAMETERS" if owned else "TRAIN_PARAMETERS")))
            assert packet["role"]==("INVENTED_PARAMETER_LISTS" if owned else "TRAIN_OCCURRENCE_LIST_CERTIFICATES")
            mapping=packet["result"]["shared"]["assignment"]["lists"]
            target=spec["target"] if owned else "shedy"
            expected=spec["expected_labels"] if owned else ["lshedy","shedy","sheedy","shey"]
            assert set(expected)==set(mapping[target])
            tables,mobile=study.alternatives(mapping)
            seal=science.signature(tables)
            if parent:
                assert parent["map_seal"] == seal
            checkpoint("BOTH", "PARAMETERS_SEALED")
            projected, coverage = {}, {}
            if mobile>=20:
                for view in VIEWS:
                    path = paths[view]
                    raw = read(path, spec["sources"][path], scope.TAG if not owned else "INVENTED_QUERY")
                    assert len(raw) < 16*1024**2
                    body = gzip.decompress(raw)
                    assert len(body) < 64*1024**2
                    projected[view], coverage[view] = scope.project_records(body, grant, split, phase=="auditor")
                    del body, raw
                    c = coverage[view]
                    assert c["groups"] == sorted(grant["groups"])
                    assert (c["records"], c["words"], c["glyphs"]) == GEOMETRY[view]
                    checkpoint(view, "VALIDATED_PROJECTION")
                result=study.measure(VIEWS,projected,grant["groups"],tables,mobile,target,expected,phase=="auditor",checkpoint)
            else:
                result=dict(outcome="TRAIN_MOBILITY_GATE",mobile_train_types=mobile)
            assert science.signature(tables)==seal
            if owned:
                assert result["outcome"] == spec["invented_expected"]
            result.update(coverage=coverage, role="INVENTED" if owned else scope.TAG,
                          map_seal=seal, independent_confirmation=False)
            file = directory/(phase+"_aggregate.json")
            save(file, result)
            digest = hashlib.sha256(file.read_bytes()).hexdigest()
            if parent:
                assert digest == parent["sha256"] == hashlib.sha256((directory/"producer_aggregate.json").read_bytes()).hexdigest()
            budget()
            assert sum(p.stat().st_size for p in directory.iterdir() if p.is_file()) < 16*1024**2
            receipt = dict(status="PASS", freeze=freeze, sha256=digest, map_seal=seal,
                           seconds=time.monotonic()-start, peak_sampled_bytes=peak,
                           outcome=result["outcome"], protected_reads=0 if owned or mobile<20 else 2,
                           parameter_reads=1, role_metadata_reads=2 if owned else 3)
            save(directory/(phase+"_receipt.json"), receipt)
            print(json.dumps(receipt))
    except BaseException as error:
        save(directory/(phase+"_original_failure.json"), dict(error=repr(error), admissions=admissions,
             unused_passes_retired=True))
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("producer", "auditor"))
    parser.add_argument("--spec", required=True)
    parser.add_argument("--freeze", required=True)
    args = parser.parse_args()
    run(args.phase, args.spec, args.freeze)
