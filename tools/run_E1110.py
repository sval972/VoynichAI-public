"""Frozen local-q joint prediction, reusing only verified TRAIN ledgers."""
import gzip,hashlib,json,sys,time,unittest
from pathlib import Path
from fractions import Fraction as F
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.local_q_joint import prepare,score,expectations,draw,digest,summarize
from src.statistics.q_prefix_conditioning import holm

def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def dump(path,data):
    (ROOT/path).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')

def gzjson(path,data):
    (ROOT/path).write_bytes(gzip.compress((json.dumps(data,separators=(',',':'))+'\n').encode(),mtime=0))

def mean_receipt(expected):
    return dict(all_pairs=str(expected['all_pairs']),adjacent=str(expected['adjacent']),
                groups={g:{k:str(v) for k,v in data.items()} for g,data in expected['groups'].items()})

def main():
    start=time.monotonic();reg=load('data/metadata/E1110_preregistration.json')
    for path,h in reg['bindings'].items():
        assert sha(path)==h,path
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_local_q_joint.py'))
    assert result.wasSuccessful()
    paths=['src/statistics/local_q_joint.py','tests/test_local_q_joint.py','tools/run_E1110.py','src/statistics/q_prefix_conditioning.py']
    freeze=ROOT/'data/metadata/E1110_code_freeze.json';assert not freeze.exists()
    dump('data/metadata/E1110_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),
        bindings={p:sha(p) for p in paths},tests=result.testsRun,before_scoring=True))
    out=ROOT/'results/E1110/v1';out.mkdir(parents=True,exist_ok=False)
    dump('results/E1110/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),argv=sys.argv,executable=sys.executable))
    splits=load('data/metadata/folio_split.json');prepared=[]
    for k,config in enumerate(('ZL_EVA','ZL_STA','IT_EVA','IT_STA')):
        with gzip.open(ROOT/'results/E1109/v1'/config/'occurrences.jsonl.gz','rt',encoding='utf-8') as handle:
            ledger=[json.loads(line) for line in handle]
        assert all(splits[r['group']]['split']=='train' and r['page'] in splits[r['group']]['pages'] for r in ledger)
        plan=prepare(ledger)
        folder=out/config;folder.mkdir()
        gzjson((folder/'plan.json.gz').relative_to(ROOT),plan)
        prepared.append(dict(configuration=config,index=k,plan=plan))
    readiness=[dict(configuration=r['configuration'],**r['plan']['support']) for r in prepared]
    dump('results/E1110/v1/readiness.json',readiness)
    if not all(r['ready'] for r in readiness):
        dump('results/E1110/v1/complete.json',dict(complete=True,outcome='UNASSESSABLE_SUPPORT',seconds=time.monotonic()-start))
        print('Support gate FAILED; reference/effect evaluation not run',readiness,flush=True)
        return
    summaries=[]
    for item in prepared:
        config=item['configuration'];k=item['index'];plan=item['plan'];folder=out/config
        observed=score(plan,plan['original']);mean=expectations(plan)
        dump((folder/'observed.json').relative_to(ROOT),observed)
        dump((folder/'expectation.json').relative_to(ROOT),mean_receipt(mean))
        aggregates=[]
        with gzip.GzipFile(filename=str(folder/'replicates.jsonl.gz'),mode='wb',mtime=0) as output:
            for r in range(reg['replicates']):
                seed=1110000+100000*k+r
                bits=draw(plan,seed)
                values=score(plan,bits)
                output.write((json.dumps(dict(replicate=r,seed=seed,q_sha256=digest(bits),**values),separators=(',',':'))+'\n').encode())
                aggregates.append({name:values[name] for name in ('all_pairs','adjacent')})
                assert time.monotonic()-start<reg['phase_seconds']
        summary=summarize(observed,mean,aggregates)
        summary.update(configuration=config,support=plan['support'],observed_groups=observed['groups'],
            expected_groups=mean_receipt(mean)['groups'])
        # All line sizes and q counts are retained as an observation, not a selected stratum.
        histogram={}
        for line in plan['lines']:
            key=str(len(line['slots']))+','+str(sum(plan['original'][i] for i in line['slots']))
            histogram[key]=histogram.get(key,0)+1
        summary['observed_line_histogram_size_qcount']=histogram
        dump((folder/'summary.json').relative_to(ROOT),summary)
        summaries.append(summary)
        print(config,'all-pair obs',summary['all_pairs']['observed'],'mean',summary['all_pairs']['exact_mean'],
              'excess',round(summary['all_pairs']['excess'],6),'rank',summary['all_pairs']['two_sided_rank'],flush=True)
        assert sum(f.stat().st_size for f in out.rglob('*') if f.is_file())<reg['output_cap_bytes']
    adjusted=holm([F(s['all_pairs']['two_sided_rank']) for s in summaries])
    for s,p in zip(summaries,adjusted):
        s['primary_holm']=str(p)
    significant=all(p<=F(1,20) for p in adjusted)
    positive=all(s['all_pairs']['excess']>0 for s in summaries)
    negative=all(s['all_pairs']['excess']<0 for s in summaries)
    outcome='LINE_STATE_PATTERN' if significant and positive else ('LINE_AVOIDANCE_PATTERN' if significant and negative else 'NO_ROBUST_DEPARTURE')
    dump('results/E1110/v1/summary.json',dict(configurations=summaries,outcome=outcome))
    dump('results/E1110/v1/exposure.json',dict(utc=datetime.now(timezone.utc).isoformat(),verified_train_ledger_reuse=True,
        new_source_raw_corpus_or_image=False,protected_text_opened=False,all_qy_local_margins_preserved=True,
        all_bases_endings_positions_preserved=True,views_correlated=True))
    dump('results/E1110/v1/complete.json',dict(complete=True,seconds=time.monotonic()-start,tests=result.testsRun))

if __name__=='__main__':
    main()
