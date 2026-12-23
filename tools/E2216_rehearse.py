"""Bind the implementation before a complete full-size invented study."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2216 as run
from tools.E2216_verify import verify


def main():
    paths=set()
    for module in list(sys.modules.values()):
        filename=getattr(module,"__file__",None)
        if filename:
            path=Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix==".py":
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update({run.PROTOCOL,"tools/E2216_qualify.py",
                  "results/E2216/preparation/final_repair1/qualification.json",
                  "results/E2216/preparation/regressions_repair1.json",
                  "experiments/E2216_NUMERICAL_PREPARATION_CORRECTION.md",
                  "results/preparation/20261119_endogenous_width_repair1/qualification.json",
                  "results/preparation/20261119_endogenous_width/cost_forecast.json"})
    assert not set(run.SOURCE)&paths
    run.write(run.OUT+"/preparation/full_rehearsal_repair1_bindings.json",
              dict(bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)},
                   actual_native_input_reads=0))
    owned_root=ROOT/run.OUT/"owned"
    before=set(owned_root.iterdir()) if owned_root.exists() else set()
    run.owned()
    added=set(owned_root.iterdir())-before
    assert len(added)==1
    directory=next(iter(added)).relative_to(ROOT).as_posix()
    verify(directory,True)


if __name__=="__main__":
    main()
