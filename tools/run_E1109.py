"""Run the registered exact q-prefix mechanism comparison on saved TRAIN."""
import gzip
import hashlib
import json
from pathlib import Path
import sys,time,unittest
from datetime import datetime,timezone
from fractions import Fraction

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.q_prefix_conditioning import collect,measure,support,holm,rational,CELLS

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
    p=load('data/metadata/E1109_preregistration.json')
    for path,digest in p['bindings'].items():
        assert sha(path)==digest,path
    suite=unittest.TestSuite()
    for pattern in ('test_q_prefix_conditioning.py','test_conditional_layout.py','test_hypergeometric_recurrence_reference.py'):
        suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pattern))
    tests=unittest.TextTestRunner(verbosity=1).run(suite)
    assert tests.wasSuccessful()
    freeze=ROOT/'data/metadata/E1109_code_freeze.json'
    assert not freeze.exists()
    paths=['src/statistics/q_prefix_conditioning.py','tests/test_q_prefix_conditioning.py','tools/run_E1109.py',
           'src/statistics/conditional_layout.py','src/statistics/hypergeometric_recurrence_reference.py']
    dump('data/metadata/E1109_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),
        bindings={f:sha(f) for f in paths},tests=tests.testsRun,before_native_scoring=True))
    out=ROOT/'results/E1109/v1';out.mkdir(parents=True,exist_ok=False)
    dump('results/E1109/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),argv=sys.argv,executable=sys.executable))
    split=load('data/metadata/folio_split.json')
    memberships=load('results/E030/v1/memberships.json')
    admitted=[]
    with gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as handle:
        for index,line in enumerate(handle):
            row=json.loads(line)
            assert row['split']==split[row['folio_group']]['split']=='train'
            assert row['page'] in split[row['folio_group']]['pages']
            if row['view'] in ('ZL|strict-v1','IT|strict-v1'):
                admitted.append((index,row))
    prepared=[]
    for witness in ('ZL','IT'):
        lines=sorted([(i,r) for i,r in admitted if r['view']==witness+'|strict-v1'],key=lambda item:item[1]['locus_id'])
        assert [r['locus_id'] for _,r in lines]==sorted(memberships[witness+'|strict-v1|native'])
        for rep in ('EVA','STA'):
            config=witness+'_'+rep;folder=out/config;folder.mkdir()
            strata,ledger=collect(lines,rep)
            ready=support(strata)
            ready.update(configuration=config,source_boundaries=len(ledger),excluded_empty_base=sum(r['excluded'] for r in ledger))
            gzjson((folder/'strata.json.gz').relative_to(ROOT),strata)
            with gzip.GzipFile(filename=str(folder/'occurrences.jsonl.gz'),mode='wb',mtime=0) as zipped:
                for row in ledger:
                    zipped.write((json.dumps(row,separators=(',',':'))+'\n').encode())
            prepared.append(dict(configuration=config,strata=strata,readiness=ready))
    dump('results/E1109/v1/readiness.json',[r['readiness'] for r in prepared])
    if not all(r['readiness']['ready'] for r in prepared):
        dump('results/E1109/v1/complete.json',dict(complete=True,outcome='UNASSESSABLE_SUPPORT',seconds=time.monotonic()-start))
        print('E1109 support gate failed; no conditional effect evaluation',flush=True)
        for r in prepared:
            print(r['configuration'],r['readiness'],flush=True)
        return
    summaries=[]
    for preparedrow in prepared:
        config=preparedrow['configuration'];strata=preparedrow['strata']
        result=measure(strata)
        bygroup={group:measure([s for s in strata if s['group']==group]) for group in sorted({s['group'] for s in strata})}
        raw={cell:sum(s['counts'][cell] for s in strata) for cell in CELLS}
        result.update(configuration=config,readiness=preparedrow['readiness'],by_group=bygroup,raw_aggregate=raw)
        dump('results/E1109/v1/'+config+'/summary.json',result)
        summaries.append(result)
        print(config,'excess',round(result['excess']['decimal'],6),'log2LR_OR2',round(result['log2_likelihood_ratio_or2'],6),
              'upper',result['upper_tail']['decimal'],flush=True)
        assert time.monotonic()-start<p['phase_seconds']
        assert sum(f.stat().st_size for f in out.rglob('*') if f.is_file())<p['output_cap_bytes']
    adjusted=holm([Fraction(s['upper_tail']['exact']) for s in summaries])
    for s,adj in zip(summaries,adjusted):
        s['upper_tail_holm']=rational(adj)
    positive=all(Fraction(s['likelihood_ratio_or2']['exact'])>1 and Fraction(s['upper_tail_holm']['exact'])<=Fraction(1,20) for s in summaries)
    negative=all(Fraction(s['likelihood_ratio_or2']['exact'])<=1 for s in summaries)
    dump('results/E1109/v1/summary.json',dict(configurations=summaries,
        outcome='NEIGHBOR_OR2_SUPPORTED' if positive else ('OR2_NOT_SUPPORTED' if negative else 'INCONCLUSIVE')))
    dump('results/E1109/v1/exposure.json',dict(utc=datetime.now(timezone.utc).isoformat(),
        source_sha256=sha('results/E030/v1/records.jsonl.gz'),existing_train_reuse_only=True,
        protected_text_opened=False,new_source_or_image=False,views_correlated=True,
        strip_exactly_one_q=True,all_source_endings_preserved=True))
    dump('results/E1109/v1/complete.json',dict(complete=True,seconds=time.monotonic()-start,tests=tests.testsRun))

if __name__=='__main__':
    main()
