"""Qualify independent counting, precision50 algebra and isolated native dispatch."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2230 as run
from tools import E2230_verify as verifier
from tools import qualify_pair_class_accounting as math_checks


def dispatch():
    freeze,encoded = "f"*40,b'{"source_free":true}\n'
    original = (run.load,run.run_once,run.read_archive,run.files.digest,run.subprocess.check_output,sys.argv)
    calls = []
    def command(args,**kwargs):
        if args == ["git","rev-parse","HEAD"]:
            return freeze+"\n"
        assert args[:2] == ["git","show"]
        path = args[2].split(":",1)[1]
        return encoded if path == run.REG else (ROOT/path).read_bytes()
    def digest(path):
        if Path(path).resolve() == (ROOT/run.REG).resolve():
            return sha256(encoded).hexdigest()
        assert Path(path).resolve() not in {(ROOT/p).resolve() for p in run.SOURCE}
        return original[3](path)
    def forbidden(*args,**kwargs):
        raise AssertionError("Actual source admission attempted")
    def load(path):
        if path == run.REG:
            return dict(sources=run.SOURCE,bindings={},qualification="invented_qualification")
        if path.endswith("/producer_complete.json"):
            return dict(status="COMPLETE",freeze_commit=freeze,outputs={})
        assert path == "invented_qualification"
        return dict(status="PASS")
    def phase(sources,out,audit,received,owned=False):
        assert sources == run.SOURCE and out == run.OUT and received == freeze and not owned
        calls.append("auditor" if audit else "producer")
        return dict(status="SOURCE_FREE_SENTINEL",audit=audit)
    try:
        run.load,run.run_once,run.read_archive = load,phase,forbidden
        run.files.digest,run.subprocess.check_output = digest,command
        for audit in (False,True):
            sys.argv = [run.CODE,"--freeze-commit",freeze]+(["--audit"] if audit else [])
            output = StringIO()
            with redirect_stdout(output):
                run.main()
            assert json.loads(output.getvalue()) == dict(status="SOURCE_FREE_SENTINEL",audit=audit)
    finally:
        run.load,run.run_once,run.read_archive,run.files.digest,run.subprocess.check_output,sys.argv = original
    return calls


def main():
    started = time.monotonic()
    output = StringIO()
    with redirect_stdout(output):
        math_checks.main()
    proof = json.loads(output.getvalue())
    cases = [
        (["aa aa ab ac abc","aa ab"],{"aa","ab"}),
        (["a b c","aa ab bb"],set()),
        (["abc abc abd aXd","q qy"],{"abc","abd","q"}),
        (["a bb ccc"],{"a","bb","ccc"})]
    for texts,stock in cases:
        assert verifier.indexed_counts(texts,stock) == run.study.accounting.pair_counts(texts,stock)
        assert verifier.indexed_counts(texts,stock) == run.study.accounting.pair_counts(texts,stock,True)
    toy = math_checks.book({"2_0":[800,16],"2_2":[200,0]},{"2_0":[200,4],"2_2":[800,0]})
    expected = run.study.accounting.infer(toy,"HURDLE_FRESH",run.study.accounting.draw_indices(20,10))["point"]
    precise = verifier.decimal_point(toy,"HURDLE_FRESH")
    maximum = run.compare(precise,{key:expected[key] for key in precise})
    proof.update(indexed_count_cases=len(cases),precision50_point_maximum_delta=maximum,
                 native_entrypoint_branches=dispatch(),seconds=time.monotonic()-started)
    print(json.dumps(proof))


if __name__ == "__main__":
    main()
