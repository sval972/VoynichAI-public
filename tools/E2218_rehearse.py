"""Bind and deliver the complete owned vocabulary-history diagnosis."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2218 as run
from tools.E2218_verify import verify


def main():
    paths=set()
    for module in list(sys.modules.values()):
        filename=getattr(module,"__file__",None)
        if filename:
            path=Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix==".py":
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update({run.PROTOCOL,"tools/E2218_qualify.py","tools/qualify_full_alphabet_stock.py",
        "results/E2218/preparation/final/qualification.json","results/E2218/preparation/regressions.json",
        "results/E2218/preparation/full_alphabet/qualification.json",
        "results/preparation/20261119_vocabulary_history/qualification.json",
        "results/preparation/20261119_vocabulary_history/cost_forecast.json",
        "results/preparation/20261119_vocabulary_history/final_cost_bound.json"})
    assert not set(run.SOURCE)&paths
    run.write(run.OUT+"/preparation/full_rehearsal_bindings.json",
              dict(bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)},actual_native_input_reads=0))
    owned_root=ROOT/run.OUT/"owned"
    before=set(owned_root.iterdir()) if owned_root.exists() else set()
    run.owned()
    added=set(owned_root.iterdir())-before
    assert len(added)==1
    directory=next(iter(added)).relative_to(ROOT).as_posix()
    verify(directory,True)


if __name__=="__main__":
    main()
