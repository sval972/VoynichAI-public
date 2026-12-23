"""Bind source-free full-volume common-support calibration delivery."""
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2226 as run
from tools import E2226_verify as verifier


def code_paths():
    paths=set()
    for module in list(sys.modules.values()):
        filename=getattr(module,'__file__',None)
        if filename:
            path=Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix=='.py':
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update({run.PROTOCOL,'tools/E2226_rehearse.py','tools/E2226_register.py','tools/E2226_qualify.py',
        'experiments/20261120_CURRENT_RECALL_MATCH_DECISION.md',
        'data/metadata/20261120_CURRENT_RECALL_MATCH_E2225_source_history.json'})
    paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/run.OUT/'preparation/final_small').rglob('*') if path.is_file())
    return paths


def main():
    small=run.load(run.OUT+'/preparation/final_small/qualification.json')
    assert small['status']=='PASS' and small['native_entrypoint_branches']==['producer','auditor']
    bindings={path:run.files.digest(ROOT/path) for path in sorted(code_paths())}
    run.write(run.OUT+'/preparation/full_rehearsal_bindings.json',dict(bindings=bindings,actual_input_admissions=0))
    directory=run.OUT+'/owned/'+str(time.time_ns())
    run.write(directory+'/started.json',dict(actual_input_admissions=0,protected_input_admissions=0))
    try:
        p=run.run_once(run.OWNED_SOURCE,run.OWNED_SHA,directory,False,'0'*40,True)
        a=run.run_once(run.OWNED_SOURCE,run.OWNED_SHA,directory,True,'0'*40,True)
        independent=verifier.verify(directory,True)
        conservative=1.5*max(p['seconds'],a['seconds'],independent['seconds'])
        assert conservative<run.HARD_SECONDS
        assert all(run.files.digest(ROOT/path)==expected for path,expected in bindings.items())
        run.write(directory+'/qualification.json',dict(status='PASS',producer=p,auditor=a,independent=independent,
            conservative_max_seconds=conservative,actual_input_admissions=0,protected_input_admissions=0))
        print(directory)
    except BaseException as error:
        import traceback
        run.write(directory+'/owned_original_failure.json',dict(type=type(error).__name__,error=str(error),
            traceback=traceback.format_exc(),actual_input_admissions=0))
        raise


if __name__=='__main__':
    main()
