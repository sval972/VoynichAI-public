"""Execute the new line-boundary comparison on saved TRAIN only."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import time
import unittest
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.line_reset import boundary_rows, ResetComparison, summarize

def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def dump(path,data):
    (ROOT/path).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')

def gzjson(path,data):
    (ROOT/path).write_bytes(gzip.compress((json.dumps(data,separators=(',',':'))+'\n').encode(),mtime=0))

def main():
    start=time.monotonic()
    p=load('data/metadata/E1108_preregistration.json')
    for path,h in p['bindings'].items():
        assert sha(path)==h,path
    test=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_line_reset.py'))
    assert test.wasSuccessful()
    freeze=ROOT/'data/metadata/E1108_code_freeze.json'
    paths=['src/statistics/line_reset.py','tests/test_line_reset.py','tools/run_E1108.py']
    assert not freeze.exists()
    dump('data/metadata/E1108_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),
        bindings={f:sha(f) for f in paths},tests=test.testsRun,before_native_scoring=True))
    out=ROOT/'results/E1108/v1'
    out.mkdir(parents=True,exist_ok=False)
    dump('results/E1108/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),
        python=platform.python_version(),executable=sys.executable,temp=os.environ.get('TEMP'),argv=sys.argv))
    split=load('data/metadata/folio_split.json')
    folds=load('data/metadata/E005_development_folds.json')['folds']
    membership=load('results/E030/v1/memberships.json')
    lines=[]
    with gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as handle:
        for number,raw in enumerate(handle):
            row=json.loads(raw)
            assert row['split']=='train' and split[row['folio_group']]['split']=='train'
            assert row['page'] in split[row['folio_group']]['pages']
            if row['view'] in ('ZL|strict-v1','IT|strict-v1'):
                lines.append(row)
    prepared={};readiness=[]
    for witness in ('ZL','IT'):
        selected=[r for r in lines if r['view']==witness+'|strict-v1']
        assert sorted(r['locus_id'] for r in selected)==sorted(membership[witness+'|strict-v1|native'])
        for representation in ('EVA','STA'):
            config=witness+'_'+representation
            events,ledger=boundary_rows(selected,representation)
            for e in events:
                e['fold']=folds[e['group']]
            cross=[r for r in events if r['kind']=='cross']
            ready=dict(configuration=config,n_cross=len(cross),groups_cross=len({r['group'] for r in cross}),
                       n_within=sum(r['kind']=='within' for r in events))
            ready['passed']=ready['n_cross']>=100 and ready['groups_cross']>=10
            readiness.append(ready)
            folder=out/config;folder.mkdir()
            gzjson((folder/'boundary_eligibility.json.gz').relative_to(ROOT),ledger)
            prepared[config]=events
    dump('results/E1108/v1/readiness.json',readiness)
    if not all(r['passed'] for r in readiness):
        dump('results/E1108/v1/complete.json',dict(complete=True,ready=False,seconds=time.monotonic()-start,
            outcome='UNASSESSABLE; support gate failed; no scoring'))
        print('E1108 support gate FAILED; comparison parked',readiness,flush=True)
        return
    summaries=[]
    for config,events in prepared.items():
        folder=out/config
        scored=[]
        models=[]
        for fold in range(5):
            fitting=[r for r in events if r['fold']!=fold]
            evaluation=[r for r in events if r['fold']==fold]
            assert not {r['group'] for r in fitting}&{r['group'] for r in evaluation}
            model=ResetComparison(fitting)
            models.append(dict(fold=fold,fit_groups=sorted({r['group'] for r in fitting}),
                eval_groups=sorted({r['group'] for r in evaluation}),within=model.within.snapshot(),cross=model.cross.snapshot()))
            for row in evaluation:
                laws=model.probabilities(row)
                exact={k:(v if row['q'] else 1-v) for k,v in laws.items()}
                selected=model.within if row['kind']=='within' else model.cross
                support=dict(context=sum(selected.c.get(tuple(row['c']),{}).values()),
                             binary_context=sum(selected.cb.get((tuple(row['c']),row['b']),{}).values()))
                scored.append(dict(**row,p={k:float(v) for k,v in exact.items()},
                                   exact={k:str(v) for k,v in exact.items()},support=support))
            assert time.monotonic()-start<p['phase_seconds']
        gzjson((folder/'models.json.gz').relative_to(ROOT),models)
        with gzip.GzipFile(filename=str(folder/'predictions.jsonl.gz'),mode='wb',mtime=0) as zipped:
            for row in scored:
                zipped.write((json.dumps(row,separators=(',',':'))+'\n').encode())
        summary=summarize(scored)
        summary['configuration']=config
        summary['unseen']={kind:dict(context=sum(r['support']['context']==0 for r in scored if r['kind']==kind),
            binary_context=sum(r['support']['binary_context']==0 for r in scored if r['kind']==kind)) for kind in ('within','cross')}
        dump((folder/'summary.json').relative_to(ROOT),summary)
        summaries.append(summary)
        print(config,'cross gain',round(summary['cross']['gains']['continue_over_reset']['equal_group'],6),
              'within check',round(summary['within']['gains']['continue_over_reset']['equal_group'],6),flush=True)
        assert sum(f.stat().st_size for f in out.rglob('*') if f.is_file())<p['output_cap_bytes']
    control=all(s['within']['gains']['continue_over_reset']['equal_group']>0 for s in summaries)
    positive=all(s['cross']['gains']['continue_over_reset']['equal_group']>.01 and
                 s['cross']['gains']['continue_over_reset']['bootstrap_low']>0 for s in summaries)
    negative=all(s['cross']['gains']['continue_over_reset']['equal_group']<-.01 and
                 s['cross']['gains']['continue_over_reset']['bootstrap_high']<0 for s in summaries)
    dump('results/E1108/v1/summary.json',dict(configurations=summaries,within_check=control,
        outcome='UNASSESSABLE_POSITIVE_CHECK' if not control else ('CONTINUATION_SUPPORTED' if positive else
            ('RESET_PREFERRED' if negative else 'INCONCLUSIVE'))))
    dump('results/E1108/v1/exposure.json',dict(utc=datetime.now(timezone.utc).isoformat(),existing_train_reuse_only=True,
        protected_text_opened=False,new_source_or_image=False,source_sha256=sha('results/E030/v1/records.jsonl.gz'),
        physical_line_identity_not_certified=True,witnesses_and_representations_correlated=True))
    dump('results/E1108/v1/complete.json',dict(complete=True,ready=True,seconds=time.monotonic()-start,tests=test.testsRun))

if __name__=='__main__':
    main()
