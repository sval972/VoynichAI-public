"""Qualify both native command-line branches with source opening replaced by a sentinel."""
import ast
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2221 as run


def main():
    started = time.monotonic()
    old = (ROOT/"results/E2221/launcher_original_failure/E2221.py").read_text(encoding="utf-8")
    new = (ROOT/run.CODE).read_text(encoding="utf-8")
    before, after = ast.parse(old), ast.parse(new)
    additions = [node for node in after.body if isinstance(node,ast.Import)
                 and [alias.name for alias in node.names] == ["json"]]
    assert len(additions) == 1
    after.body.remove(additions[0])
    assert ast.dump(before,include_attributes=False) == ast.dump(after,include_attributes=False)
    assert not (ROOT/run.OUT/"producer_started.json").exists()
    assert not (ROOT/run.OUT/"producer_source_journal.json").exists()
    freeze = "f"*40
    calls = []
    run.load = lambda path: (dict(source=run.SOURCE,bindings={},qualification="fake_qualification")
                            if path == run.REG else
                            dict(status="COMPLETE",freeze_commit=freeze,outputs={})
                            if path.endswith("/producer_complete.json") else dict(status="PASS"))
    def checked_command(arguments, **kwargs):
        if arguments == ["git","rev-parse","HEAD"]:
            return freeze+"\n"
        assert arguments[:2] == ["git","show"]
        path = arguments[2].split(":",1)[1]
        assert path in (run.REG,run.CODE,run.PROTOCOL)
        return (ROOT/path).read_bytes()
    run.subprocess.check_output = checked_command
    run.schema.markers.aligned.edit.coverage.setup.layout_metadata = lambda: ({"fake":"split"},{"fake":"folds"})
    def forbidden_input(*args,**kwargs):
        raise AssertionError("Source opening attempted")
    run.read_archive = forbidden_input
    def fake_phase(path, expected, split, folds, out, audit, commit, owned=False):
        assert (path,expected) == next(iter(run.SOURCE.items()))
        assert split == {"fake":"split"} and folds == {"fake":"folds"}
        assert out == run.OUT and commit == freeze and not owned
        calls.append("auditor" if audit else "producer")
        return dict(status="SENTINEL_SOURCE_FREE",audit=audit,actual_input_admissions=0)
    run.run_once = fake_phase
    for audit in (False,True):
        sys.argv = [run.CODE,"--freeze-commit",freeze]+(["--audit"] if audit else [])
        output = StringIO()
        with redirect_stdout(output):
            run.main()
        assert json.loads(output.getvalue()) == dict(
            status="SENTINEL_SOURCE_FREE",audit=audit,actual_input_admissions=0)
    assert calls == ["producer","auditor"]
    proof = dict(status="PASS",seconds=time.monotonic()-started,
        code_change="One json import, AST otherwise identical",native_entrypoint_branches=calls,
        real_source_opening_replaced_by_guard=True,actual_input_admissions=0,
        protected_payload_reads=0,scientific_AST_changes=0)
    path = ROOT/run.OUT/"preparation/launcher_qualification.json"
    assert not path.exists()
    path.write_text(json.dumps(proof,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(proof))


if __name__ == "__main__":
    main()
