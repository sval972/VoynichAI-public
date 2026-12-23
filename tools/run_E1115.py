"""Execute the frozen exact complete-line conditional ordering laws."""
import gzip,hashlib,json,sys,time,unittest
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.complete_line_order import blocks,order_law,readiness,summarize
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def dump(p,obj):
    with (ROOT/p).open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2);f.write('\n')
def gz(p,obj):
    with (ROOT/p).open('xb') as f:f.write(gzip.compress(json.dumps(obj,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1115_preregistration.json')
    for p,h in reg['bindings'].items():assert sha(p)==h,p
    suite=unittest.defaultTestLoader.discover('tests',pattern='test_complete_line_order.py')
    tests=unittest.TextTestRunner().run(suite);assert tests.wasSuccessful()
    paths=['src/statistics/complete_line_order.py','tests/test_complete_line_order.py','tools/run_E1115.py']
    dump('data/metadata/E1115_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),tests=tests.testsRun,before_native=True,bindings={p:sha(p) for p in paths}))
    (ROOT/'results/E1115/v1').mkdir(parents=True,exist_ok=False)
    dump('results/E1115/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),executable=sys.executable))
    split=load('data/metadata/folio_split.json');members=load('results/E030/v1/memberships.json');source=[]
    for i,l in enumerate(gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8')):
        r=json.loads(l);assert r['split']==split[r['folio_group']]['split']=='train'
        assert r['page'] in split[r['folio_group']]['pages']
        if r['view'] in ('ZL|strict-v1','IT|strict-v1'):source.append((i,r))
    prepared=[]
    for w in ('ZL','IT'):
        rows=sorted([(i,r) for i,r in source if r['view']==w+'|strict-v1'],key=lambda x:x[1]['locus_id'])
        assert [r['locus_id'] for _,r in rows]==sorted(members[w+'|strict-v1|native'])
        edges=json.load(gzip.open(ROOT/('results/E1108/v1/'+w+'_EVA/boundary_eligibility.json.gz'),'rt'))
        for rep in ('EVA','STA'):
            config=w+'_'+rep;(ROOT/'results/E1115/v1'/config).mkdir()
            bs,meta=blocks(rows,edges,rep);laws=[order_law(b) for b in bs];ready=readiness(laws);ready['configuration']=config
            gz('results/E1115/v1/'+config+'/blocks.json.gz',bs);gz('results/E1115/v1/'+config+'/orders.json.gz',laws)
            dump('results/E1115/v1/'+config+'/geometry.json',meta)
            prepared.append((config,laws,ready));print(config,'blocks',len(bs),'variable',ready['variable_blocks'],flush=True)
    dump('results/E1115/v1/readiness.json',[s for _,_,s in prepared])
    summaries=[]
    if not all(s['ready'] for _,_,s in prepared):outcome='UNASSESSABLE_SUPPORT'
    else:
        for config,laws,ready in prepared:
            s=summarize(laws);s.update(configuration=config,readiness=ready);summaries.append(s)
        outcome='WORD_AFFINITY_SUPPORTED' if all(s['primary'] for s in summaries) else 'COMPLETE_CRITERION_NOT_MET'
    dump('results/E1115/v1/summary.json',dict(outcome=outcome,configurations=summaries))
    dump('results/E1115/v1/exposure.json',dict(existing_TRAIN_only=True,source_sha256=sha('results/E030/v1/records.jsonl.gz'),protected_text=False,new_source=False,all_inline_structure_preserved=True))
    assert time.monotonic()-start<reg['phase_seconds']
    assert sum(p.stat().st_size for p in (ROOT/'results/E1115/v1').rglob('*') if p.is_file())<reg['output_cap_bytes']
    dump('results/E1115/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start));print(outcome)
if __name__=='__main__':main()
