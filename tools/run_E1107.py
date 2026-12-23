"""Frozen E1107 runner. Only the saved TRAIN archive is admitted."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import time
import unittest
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.word_screening import ScreeningModel, triples, KINDS, summarize

def read(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def write(path,value):
    (ROOT/path).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

def verify(bindings):
    for path,digest in bindings.items():
        assert sha(path)==digest,path

def main():
    started=time.monotonic()
    p=read('data/metadata/E1107_preregistration.json')
    verify(p['bindings'])
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_word_screening.py'))
    assert tests.wasSuccessful()
    freeze=ROOT/'data/metadata/E1107_code_freeze.json'
    paths=['src/statistics/word_screening.py','tests/test_word_screening.py','tools/run_E1107.py']
    frozen=dict(utc=datetime.now(timezone.utc).isoformat(),bindings={f:sha(f) for f in paths},
                tests=tests.testsRun,before_native_scoring=True)
    if freeze.exists():
        verify(read('data/metadata/E1107_code_freeze.json')['bindings'])
    else:
        write('data/metadata/E1107_code_freeze.json',frozen)
    out=ROOT/'results/E1107/v1'
    out.mkdir(parents=True,exist_ok=False)
    write('results/E1107/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),
          executable=sys.executable,argv=sys.argv,temp=os.environ.get('TEMP'),registration_sha256=sha('data/metadata/E1107_preregistration.json'),
          code_freeze_sha256=sha('data/metadata/E1107_code_freeze.json')))
    split=read('data/metadata/folio_split.json')
    folds=read('data/metadata/E005_development_folds.json')['folds']
    members=read('results/E030/v1/memberships.json')
    records=[]
    with gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as handle:
        for source_index,line in enumerate(handle):
            r=json.loads(line)
            # Metadata checked before consulting text fields. Archive is TRAIN-only.
            assert r['split']=='train' and split[r['folio_group']]['split']=='train'
            assert r['page'] in split[r['folio_group']]['pages']
            if r['view'] not in ('ZL|strict-v1','IT|strict-v1'):
                continue
            records.append((source_index,r))
    configurations=[]
    for witness in ('ZL','IT'):
        view=witness+'|strict-v1'
        selected=[(i,r) for i,r in records if r['view']==view]
        assert sorted(r['locus_id'] for _,r in selected)==sorted(members[view+'|native'])
        for representation in ('EVA','STA'):
            label=witness+'_'+representation
            folder=out/label
            folder.mkdir()
            alphabet=tuple('abcdefghijklmnopqrstuvxyz') if representation=='EVA' else tuple(
                item['unit'] for item in read('results/E712/v1/'+witness+'_strict-v1_native_STA/analysis.json')['preferences'])
            events=[]
            for source_index,r in sorted(selected,key=lambda pair:pair[1]['locus_id']):
                words=[tuple(w) for w in r['tokens']] if representation=='EVA' else [tuple(w) for w in r['units']]
                assert all(set(w)<=set(alphabet) for w in words)
                for row in triples(words):
                    events.append(dict(**row,source_index=source_index,locus=r['locus_id'],page=r['page'],
                                       group=r['folio_group'],fold=folds[r['folio_group']]))
            scored=[]
            complexity=[]
            for fold in range(5):
                fitting=[r for r in events if r['fold']!=fold]
                evaluation=[r for r in events if r['fold']==fold]
                fitgroups={r['group'] for r in fitting}
                evalgroups={r['group'] for r in evaluation}
                assert fitting and evaluation and not fitgroups&evalgroups
                model=ScreeningModel(fitting,alphabet)
                write((folder/f'model_fold{fold}.json').relative_to(ROOT),dict(fold=fold,fit_groups=sorted(fitgroups),
                      eval_groups=sorted(evalgroups),n_fit=len(fitting),n_eval=len(evaluation),**model.snapshot()))
                complexity.append(dict(fold=fold,rows={k:len(model.tables[k]) for k in KINDS},
                    nonzero_cells={k:sum(len(v) for v in model.tables[k].values()) for k in KINDS},
                    nominal_parameters={k:len(model.tables[k])*(len(alphabet)-1) for k in KINDS}))
                for r in evaluation:
                    probabilities={k:model.probabilities(k,r)[alphabet.index(r['y'])] for k in KINDS}
                    scored.append(dict(**r,p=probabilities,support={k:model.support(k,r) for k in KINDS}))
                assert time.monotonic()-started<p['phase_seconds']
            with gzip.GzipFile(filename=str(folder/'predictions.jsonl.gz'),mode='wb',mtime=0) as zipped:
                for row in scored:
                    zipped.write((json.dumps(row,separators=(',',':'))+'\n').encode('utf-8'))
            summary=summarize(scored)
            summary['configuration']=label
            summary['alphabet']=alphabet
            summary['complexity']=complexity
            summary['folds']=[dict(fold=f,n=sum(r['fold']==f for r in scored),
                losses={k:sum(-__import__('math').log2(r['p'][k]) for r in scored if r['fold']==f)/sum(r['fold']==f for r in scored)
                        for k in KINDS}) for f in range(5)]
            write((folder/'summary.json').relative_to(ROOT),summary)
            configurations.append(summary)
            print(label,summary['n'],'targets',len(summary['groups']),'groups',
                  {name:round(value['equal_group'],6) for name,value in summary['gains'].items()},flush=True)
            assert sum(f.stat().st_size for f in out.rglob('*') if f.is_file())<p['output_cap_bytes']
    write('results/E1107/v1/summary.json',dict(configurations=configurations,
        primary=all(c['gains']['state_over_lex']['criterion'] for c in configurations),
        secondary=all(c['gains']['lex_over_edge']['criterion'] for c in configurations)))
    write('results/E1107/v1/exposure.json',dict(utc=datetime.now(timezone.utc).isoformat(),
        source='results/E030/v1/records.jsonl.gz',source_sha256=sha('results/E030/v1/records.jsonl.gz'),
        memberships_sha256=sha('results/E030/v1/memberships.json'),
        existing_train_reuse_only=True,new_raw_source=False,protected_text_opened=False,
        folds_reused_not_fresh_confirmation=True,views_correlated=True))
    write('results/E1107/v1/complete.json',dict(seconds=time.monotonic()-started,tests=tests.testsRun,
        configurations=len(configurations),all_complete=True))

if __name__=='__main__':
    main()
