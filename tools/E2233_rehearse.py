"""Qualify complete invented nineteen-cohort production, audit and reconstruction."""
from pathlib import Path
import os
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2233 as run
from tools import E2233_verify as verifier


def code_paths():
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module, '__file__', None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == '.py':
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update({run.CODE,run.PROTOCOL,run.OWNED_LAYOUT,
        'tools/E2233_rehearse.py','tools/E2233_register.py','tools/E2233_qualify.py',
        'tools/E2233_verify.py','tools/qualify_count_extent_planner.py',
        'tools/qualify_count_extent_study.py','tools/benchmark_count_extent_width.py',
        'experiments/20261120_KN_WIDTH_DECISION.md','reports/E2233_PREPARATION1_REPORT.md',
        'data/metadata/20261120_KN_WIDTH_FRAME_HISTORY.json',
        'data/metadata/20261120_KN_WIDTH_MODEL_HISTORY.json',
        'data/metadata/20261120_KN_WIDTH_OWNED_FRAME_HISTORY.json',
        'data/metadata/20261120_KN_WIDTH_OWNED_MODEL_HISTORY.json',
        'data/metadata/20261120_KN_WIDTH_HISTORY_REVIEW_NOTE.json',
        'data/metadata/folio_split.json','data/metadata/E005_development_folds.json'})
    paths.update(run.OWNED_SOURCE)
    for directory in ('results/preparation/20261120_kn_width', run.OUT+'/preparation/final_controls'):
        paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/directory).rglob('*') if p.is_file())
    return paths


def main():
    controls = run.load(run.OUT+'/preparation/final_controls/qualification.json')
    assert controls['status'] == 'PASS' and controls['native_entrypoint_branches'] == ['producer','auditor']
    assert run.load('results/preparation/20261120_kn_width/benchmark1/pair_check.json')['status'] == 'PASS'
    nonce = str(time.time_ns())
    directory = run.OUT+'/owned/'+nonce
    binding_path = run.OUT+'/preparation/rehearsal_'+nonce+'_bindings.json'
    bindings = {path:run.files.digest(ROOT/path) for path in sorted(code_paths())}
    run.write(binding_path,dict(bindings=bindings,native_source_body_admissions=0))
    run.write(directory+'/started.json',dict(pid=os.getpid(),started_unix=time.time(),
        native_source_body_admissions=0,rehearsal_bindings=binding_path))
    print('OWNED_STARTED '+directory,flush=True)
    try:
        split,folds = run.layout(True)
        producer = run.run_once(run.OWNED_SOURCE,split,folds,directory,False,'0'*40,True)
        print('OWNED_PRODUCER_COMPLETE',flush=True)
        auditor = run.run_once(run.OWNED_SOURCE,split,folds,directory,True,'0'*40,True)
        print('OWNED_AUDITOR_COMPLETE',flush=True)
        independent = verifier.verify(directory)
        conservative = 1.5*max(producer['seconds'],auditor['seconds'],independent['seconds'])
        assert conservative < run.HARD_SECONDS
        assert all(run.files.digest(ROOT/path) == digest for path,digest in bindings.items())
        run.write(directory+'/qualification.json',dict(status='PASS',producer=producer,auditor=auditor,
            independent=independent,conservative_max_seconds=conservative,rehearsal_bindings=binding_path,
            native_source_body_admissions=0))
        run.write(directory+'/worker_finished.json',dict(status='COMPLETE',pid=os.getpid(),ended_unix=time.time()))
        print('OWNED_PASS '+directory,flush=True)
    except BaseException as error:
        import traceback
        run.write(directory+'/owned_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
            traceback=traceback.format_exc(),native_source_body_admissions=0,rehearsal_bindings=binding_path))
        raise


if __name__ == '__main__':
    main()
