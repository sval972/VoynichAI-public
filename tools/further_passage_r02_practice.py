"""Rehearse the proposed runtime against existing practice seals and invented stage faults."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from tools import further_passage_r02 as gate
from tools import phase1_lock_calibration as c
from tools.monitored_study_pass import run


def stages_fixture(folder):
    gate.check_order(folder,"custody")
    resources=folder/"resources"
    resources.mkdir(parents=True)
    c.save(folder/"example.json",{"invented":True})
    seal=c.save(folder/"custody.seal",{"example.json":gate.previous.digest(folder/"example.json")})
    for suffix,record in ((".started",{}),(".json",{"seal_sha256":seal}),(".resources.json",{})):
        c.save(resources/("custody"+suffix),record)
    gate.check_order(folder,"fit")
    for bad in ("custody.limit.json","custody.fault.json","fit.started"):
        path=resources/bad
        c.save(path,{})
        try:gate.check_order(folder,"fit")
        except AssertionError:pass
        else:raise AssertionError(bad)
        path.unlink()
    (resources/"custody.resources.json").unlink()
    try:gate.check_order(folder,"fit")
    except AssertionError:return
    raise AssertionError("missing receipt accepted")


def main():
    gate.verify_runtime()
    fixture=subprocess.run([sys.executable,"-B","-m","tools.phase1_lock_fixture"],capture_output=True)
    assert fixture.returncode==0 and fixture.stderr==b""
    assert fixture.stdout.decode().splitlines()==["Three releases at 116/144 each pass; one false release or one at 115/144 fails."]
    original=c.BOX
    grade=c.load(original/"practice_key.json")
    expected=c.load(c.OUT/"practice.json")
    ledger=Path("results/preparation/phase1/history_key_capacity.json")
    allocation=c.load(c.OUT/"allocation.json")
    assert allocation["ledger"]==gate.previous.digest(ledger)
    assert len(allocation["overlap"])==10 and not any(allocation["overlap"].values())
    for author in c.HELD:
        assert sorted(c.load(ledger)[author]["triples"],key=lambda tri:c.key([author,tri]))[:4]==allocation["addresses"][author]
    with TemporaryDirectory(dir="tmp") as td:
        root=Path(td)
        stages_fixture(root/"invented")
        c.BOX=root/"practice"
        for name in ("reference","prefix","first","second"):
            c.save(c.BOX/(name+".json"),c.load(original/(name+".json")))
        c.fit_stage()
        c.release_stage()
        c.forecast()
        for name,h in expected["sealed"].items():
            assert gate.previous.digest(c.BOX/(name+".json"))==h
        def read(name):return c.load(c.BOX/(name+".json"))
        result=gate.previous.audit(grade,read("calls"),read("predictions"),read("locks"),read("first"),read("second"),read("reference"),c.CAL)
        assert result["passed"]==expected["passed"]
        assert len(result["rows"])==80 and len(result["cells"])==22
        fields=("author","trial","arm","method","call","correct","wrong","abstained")
        assert sorted(result["rows"])==sorted([row[k] for k in fields] for row in expected["rows"])
        totals=("assigned","released","correct","wrong","abstained","accurate_releases")
        assert result["cells"]=={k:[row[n] for n in totals] for k,row in expected["summary"].items()}
    c.BOX=original
    return dict(fixture_exit=fixture.returncode,fixture_stdout=fixture.stdout.decode(),fixture_stderr=fixture.stderr.decode(),
                hashes=expected["sealed"],practice_rows=80,practice_cells=22,held_addresses_matched=20,
                empty_overlap_lists=10,ledger_sha256=allocation["ledger"],runtime_sha256=gate.previous.digest(gate.RUNTIME),
                interpreter_sha256=gate.previous.digest(Path(sys.executable)),held_stages_invoked=0)


if __name__=="__main__":
    run(gate.RUNTIME.parent,"practice",main,cpu_cap=120)
