"""Exercise the full owned delivery and independent new-output audit."""
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2225 as run
from tools import E2225_verify as verifier

PREP='results/preparation/20261120_recall_decomposition'


def code_paths():
    paths=set()
    for module in list(sys.modules.values()):
        filename=getattr(module,'__file__',None)
        if filename:
            path=Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix=='.py':
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update({run.PROTOCOL,'tools/E2225_rehearse.py','tools/E2225_register.py',
        'tools/E2225_qualify.py','tools/qualify_recall_decomposition.py',
        'experiments/20261120_RECALL_SCORE_DECISION.md',
        'reports/E2225_MATH_AND_COST_READINESS.md'})
    for folder in (PREP,run.OUT+'/preparation/packed_small'):
        paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/folder).rglob('*') if path.is_file())
    return paths


def main():
    small=run.load(run.OUT+'/preparation/packed_small/qualification.json')
    assert small['status']=='PASS' and small['native_entrypoint_branches']==['producer','auditor']
    assert run.load(PREP+'/final/math_qualification.json')['status']=='PASS'
    forecast=run.load(PREP+'/shared_index/cost_forecast.json')
    assert forecast['status']=='CONTINUE' and max(forecast['combined_phase_forecasts'].values())<run.HARD_SECONDS
    bindings={path:run.files.digest(ROOT/path) for path in sorted(code_paths())}
    run.write(run.OUT+'/preparation/full_rehearsal_bindings.json',dict(bindings=bindings,actual_input_admissions=0))
    directory=run.OUT+'/owned/'+str(time.time_ns())
    run.write(directory+'/started.json',dict(actual_input_admissions=0,protected_input_admissions=0))
    layout=run.load(run.LAYOUT)
    run.write(directory+'/invented_layout.json',layout)
    sources={corpus:{path:expected} for corpus,(path,expected) in run.OWNED.items()}
    try:
        p=run.run_once(sources,layout['split'],layout['folds'],directory,False,'0'*40,True)
        a=run.run_once(sources,layout['split'],layout['folds'],directory,True,'0'*40,True)
        independent=verifier.verify(directory,True)
        assert all(run.files.digest(ROOT/path)==expected for path,expected in bindings.items())
        run.write(directory+'/qualification.json',dict(status='PASS',producer=p,auditor=a,
            independent=independent,actual_input_admissions=0,protected_input_admissions=0))
        print(directory)
    except BaseException as error:
        import traceback
        run.write(directory+'/owned_original_failure.json',dict(type=type(error).__name__,error=str(error),
            traceback=traceback.format_exc(),actual_input_admissions=0))
        raise


if __name__=='__main__':
    main()
