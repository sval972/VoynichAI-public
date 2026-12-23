"""Execute the frozen exact two-sided TRAIN conditional law."""
import gzip,hashlib,json,sys,time,unittest
from datetime import datetime,timezone
from pathlib import Path
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.two_sided_boundary import collect
from src.statistics.q_prefix_conditioning import measure,support,holm,rational
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def dump(p,v):
    with (ROOT/p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
def gz(p,v):
    (ROOT/p).write_bytes(gzip.compress(json.dumps(v,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1114_preregistration.json')
    for p,h in reg['bindings'].items():assert sha(p)==h,p
    tests=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests',pattern='test_two_sided_boundary.py'))
    assert tests.wasSuccessful()
    paths=['src/statistics/two_sided_boundary.py','tests/test_two_sided_boundary.py','tools/run_E1114.py']
    dump('data/metadata/E1114_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),tests=tests.testsRun,before_native=True,bindings={p:sha(p) for p in paths}))
    out=ROOT/'results/E1114/v1';out.mkdir(parents=True,exist_ok=False)
    dump('results/E1114/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),executable=sys.executable))
    split=load('data/metadata/folio_split.json');members=load('results/E030/v1/memberships.json');rows=[]
    for i,l in enumerate(gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8')):
        r=json.loads(l);assert r['split']==split[r['folio_group']]['split']=='train'
        assert r['page'] in split[r['folio_group']]['pages']
        if r['view'] in ('ZL|strict-v1','IT|strict-v1'):rows.append((i,r))
    ready=[];data=[]
    for w in ('ZL','IT'):
        lines=sorted([(i,r) for i,r in rows if r['view']==w+'|strict-v1'],key=lambda z:z[1]['locus_id'])
        assert [r['locus_id'] for _,r in lines]==sorted(members[w+'|strict-v1|native'])
        for rep in ('EVA','STA'):
            config=w+'_'+rep;(out/config).mkdir()
            strata,ledger=collect(lines,rep);s=support(strata)
            s.update(configuration=config,source_boundaries=len(ledger),excluded_empty_base=sum(e['excluded'] for e in ledger))
            gz('results/E1114/v1/'+config+'/strata.json.gz',strata)
            gz('results/E1114/v1/'+config+'/occurrences.json.gz',ledger)
            ready.append(s);data.append((config,strata,s))
    dump('results/E1114/v1/readiness.json',ready)
    summaries=[]
    if not all(s['ready'] for s in ready):outcome='UNASSESSABLE_SUPPORT'
    else:
        for config,strata,s in data:
            result=measure(strata);result.update(configuration=config,readiness=s,
                by_group={g:measure([x for x in strata if x['group']==g]) for g in sorted({x['group'] for x in strata})})
            summaries.append(result)
        adj=holm([Fraction(s['upper_tail']['exact']) for s in summaries])
        for s,a in zip(summaries,adj):s['upper_tail_holm']=rational(a)
        positive=all(Fraction(s['likelihood_ratio_or2']['exact'])>1 and Fraction(s['upper_tail_holm']['exact'])<=Fraction(1,20) for s in summaries)
        negative=all(Fraction(s['likelihood_ratio_or2']['exact'])<=1 for s in summaries)
        outcome='EDGE_OR2_SUPPORTED' if positive else ('EDGE_OR2_NOT_SUPPORTED' if negative else 'INCONCLUSIVE')
    dump('results/E1114/v1/summary.json',dict(outcome=outcome,configurations=summaries))
    dump('results/E1114/v1/exposure.json',dict(existing_TRAIN_only=True,source_sha256=sha('results/E030/v1/records.jsonl.gz'),protected_text=False,new_source=False))
    assert time.monotonic()-start<reg['phase_seconds']
    assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_cap_bytes']
    dump('results/E1114/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start))
    print(outcome)
    for s in ready:print(s['configuration'],s['variable_occurrences'],s['variable_strata'],s['variable_groups'])
if __name__=='__main__':main()
