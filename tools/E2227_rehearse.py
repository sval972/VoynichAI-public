"""Bind and rehearse the exact four-input delivery using invented query records."""
from pathlib import Path
import gzip
import json
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2227 as run
from tools import E2227_verify as verifier


def code_paths():
    paths=set()
    for module in list(sys.modules.values()):
        filename=getattr(module,'__file__',None)
        if filename:
            path=Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix=='.py':
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update({run.PROTOCOL,run.NEXT,'tools/E2227_rehearse.py','tools/E2227_register.py',
        'tools/E2227_qualify.py','tools/qualify_reused_recall.py',
        'experiments/20261120_RECALL_TRANSPORT_CANDIDATE.md',
        'data/metadata/20261120_RECALL_TRANSPORT_HISTORY_REVIEW_NOTE.json'})
    paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/'data/metadata').glob('20261120_RECALL_TRANSPORT_*_source_history.json'))
    paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/'results/preparation/20261120_reused_recall').rglob('*') if path.is_file())
    return paths


def main():
    small=run.load(run.OUT+'/preparation/small/qualification.json')
    assert small['status']=='PASS' and small['native_entrypoint_branches']==['producer','auditor']
    bindings={path:run.files.digest(ROOT/path) for path in sorted(code_paths())}
    run.write(run.OUT+'/preparation/full_rehearsal_bindings.json',dict(bindings=bindings,actual_source_admissions=0))
    directory=run.OUT+'/owned/'+str(time.time_ns())
    run.write(directory+'/started.json',dict(actual_source_admissions=0,protected_source_admissions=0))
    try:
        split=run.load(run.LAYOUT)['split']
        groups=['f'+str(400+i) for i in range(17)]
        grant=dict(groups=groups,pages=[g+side for g in groups for side in ('r','v')])
        for group in groups:
            split[group]=dict(split='validation',pages=[group+'r',group+'v'])
        protected={}
        for view in run.study.VIEWS:
            path=directory+'/invented_'+view+'.jsonl.gz'
            with (ROOT/path).open('xb') as destination:
                rows=run.custody.order.authorized.transport.transport.fake_query(view,groups)
                raw=b''.join((json.dumps(row,separators=(',',':'))+'\n').encode() for row in rows)
                destination.write(gzip.compress(raw,mtime=0))
            protected[view]=(path,run.files.digest(ROOT/path))
        p=run.run_once(protected,run.OWNED_TRAIN,grant,split,directory,False,'0'*40,True)
        a=run.run_once(protected,run.OWNED_TRAIN,grant,split,directory,True,'0'*40,True)
        independent=verifier.verify(directory,True)
        conservative=1.5*max(p['seconds'],a['seconds'],independent['seconds'])
        assert conservative<run.HARD_SECONDS
        assert all(run.files.digest(ROOT/path)==digest for path,digest in bindings.items())
        run.write(directory+'/qualification.json',dict(status='PASS',producer=p,auditor=a,independent=independent,
            conservative_max_seconds=conservative,actual_source_admissions=0,protected_source_admissions=0))
        print(directory)
    except BaseException as error:
        import traceback
        run.write(directory+'/owned_original_failure.json',dict(type=type(error).__name__,error=str(error),
            traceback=traceback.format_exc(),actual_source_admissions=0,protected_source_admissions=0))
        raise


if __name__=='__main__':
    main()
