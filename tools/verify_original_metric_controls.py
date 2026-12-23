"""E061 independent frozen-word counts and 50-digit original-metric reconstruction."""
import sys,math,json,io,unittest
from pathlib import Path
from decimal import Decimal as D,getcontext
from fractions import Fraction
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
getcontext().prec=50;TOL=1e-12;reg=load('data/metadata/E061_preregistration.json');prior=prior_checks();assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
start=load('results/E061/v1/started.json');assert start['created_utc']>reg['frozen_utc']
for p,h in start['hashes'].items():assert sha(p)==h
old=readgz('results/E055/v1/selected_blocks.jsonl.gz');new=readgz('results/E057/v1/selected_blocks.jsonl.gz');cases={};queries={}
for view in sorted({s['view'] for s in old}):
 blocks=[b for s in old if s['view']==view and s['role']=='fit' for b in s['blocks']];cases['FIT|'+view]=dict(view=view,words=[w for b in blocks for w in b['words']],token_ids=[i for b in blocks for i in b['token_ids']],role='fit')
for batch,source in [('B055',old),('B057',new)]:
 for s in source:
  if s['role']=='fit':continue
  for b in s['blocks']:
   key=f"{batch}|{s['view']}|{s['book']}|{b['index']}";queries[key]=dict(batch=batch,view=s['view'],truth=s['candidate'],book=s['book'],role=s['role'],block=b['index']);cases[key]=dict(**queries[key],words=b['words'],token_ids=b['token_ids'])
module=load('results/E061/v1/module_results.json');assert module==json.loads((ROOT/'results/E061/v1/module.stdout').read_text(encoding='utf-8'));ledger=load('results/E061/v1/input_ledger.json');assert len(cases)==len(ledger)==len(module['features'])==200;checks=0;word_count=0;long_exclusions=0

def close(a,b):
 global checks
 checks+=1
 if b is None:assert a is None;return
 if (isinstance(b,str) and b=='inf') or (isinstance(b,(float,D)) and math.isinf(float(b))):assert a=='inf' or math.isinf(float(a));return
 assert math.isfinite(float(a)) and abs(float(a)-float(b))<=TOL,(a,b)

def dec(f):return D(f.numerator)/D(f.denominator)
refs={}
for index,((key,c),rec) in enumerate(zip(cases.items(),ledger)):
 assert rec['id']==key and rec['path']==f'data/interim/E061_runtime/input_{index:03d}.txt' and rec['view']==c['view'] and rec['role']==c['role'];raw=(' '.join(c['words'])+'\n').encode('utf-8');assert (ROOT/rec['path']).read_bytes()==raw and sha(rec['path'])==rec['sha256'];assert rec['tokens']==len(c['words']) and rec['characters']==sum(map(len,c['words']));expected_long=[dict(token_id=i,word=w,length=len(w)) for i,w in zip(c['token_ids'],c['words']) if len(w)>50];assert rec['long_excluded']==expected_long;long_exclusions+=len(expected_long);word_count+=len(c['words']);assert len(c['words'])==(10000 if c['role']=='fit' else 500)
 text=''.join(c['words']);counts=sorted([text.count(ch) for ch in set(text)],reverse=True);freq=[Fraction(n,len(text)) for n in counts];hist={}
 for w in c['words']:
  if len(w)>50:continue
  partition=','.join(map(str,sorted([w.count(ch) for ch in set(w)],reverse=True)));hist[partition]=hist.get(partition,0)+1
 total=sum(hist.values());pattern={k:Fraction(n,total) for k,n in hist.items()};refs[key]=dict(pattern=pattern,frequency=freq);m=module['features'][key];assert set(m['pattern'])==set(pattern) and len(m['frequency'])==len(freq)
 for k,v in pattern.items():close(m['pattern'][k],v)
 for a,b in zip(m['frequency'],freq):close(a,b)
 close(sum(m['pattern'].values()),1);close(sum(m['frequency']),1)
panels={'PRIMARY':['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'],'FINAL_FOLDED':['AR_LETTERS','EN_LETTERS','HE_FOLDED','LA_EXPANDED'],'ABJAD':['AR_LETTERS','EN_ABJAD','HE_FOLDED','LA_ABJAD'],'LITERAL':['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_LITERAL']};languages=['Arabic','English','Hebrew','Latin'];pairs={}
for name,vs in panels.items():
 assigned=dict(zip(languages,vs))
 for qid,q in queries.items():
  if q['view']==assigned[q['truth']]:
   for view in vs:pairs[qid+'>>'+view]=(qid,'FIT|'+view)
request=load('data/interim/E061_runtime/request.json');assert request['pairs']==[dict(id=k,query=pairs[k][0],candidate=pairs[k][1]) for k in sorted(pairs)];assert request['cases']==[dict(id=rec['id'],path=(ROOT/rec['path']).as_posix()) for rec in ledger]
decomp=load('results/E061/v1/decompositions.json');assert set(pairs)==set(module['distances'])==set(decomp);scores={};terms_checked=0

def coefficient(p,q):return sum(((dec(p[k])*dec(q[k])).sqrt() for k in set(p)&set(q)),D(0))
def distance(bc):return -bc.ln() if bc else D('Infinity')
for key,(qid,fitid) in pairs.items():
 a,b=refs[qid],refs[fitid];bc=coefficient(a['pattern'],b['pattern']);joint=distance(bc);freqbc=sum(((dec(x)*dec(y)).sqrt() for x,y in zip(a['frequency'],b['frequency'])),D(0));freq=distance(freqbc);pa={};pb={}
 for dest,p in [(pa,a['pattern']),(pb,b['pattern'])]:
  for k,v in p.items():
   n=sum(map(int,k.split(','))) if k else 0;dest[n]=dest.get(n,Fraction(0))+v
 lbc=coefficient(pa,pb);ld=distance(lbc);conditional=distance(bc/lbc) if lbc else None;d=decomp[key];close(module['distances'][key]['pattern'],joint);close(module['distances'][key]['frequency'],freq);close(d['original_distance'],joint);close(d['distance'],joint);close(d['length_distance'],ld);close(d['conditional_distance'],conditional);close(d['joint_coefficient'],bc);close(d['decomposed_coefficient'],bc);close(d['length_coefficient'],lbc);close(d['conditional_overlap_loss'],lbc-bc)
 assert [t['length'] for t in d['terms']]==sorted(set(pa)|set(pb))
 for t in d['terms']:
  n=t['length'];x,y=pa.get(n,Fraction(0)),pb.get(n,Fraction(0));w=(dec(x)*dec(y)).sqrt();aa={k:v/x for k,v in a['pattern'].items() if sum(map(int,k.split(',')))==n} if x else {};bb={k:v/y for k,v in b['pattern'].items() if sum(map(int,k.split(',')))==n} if y else {};cc=coefficient(aa,bb) if x and y else None
  close(t['p_mass'],x);close(t['q_mass'],y);close(t['length_weight'],w);close(t['conditional_coefficient'],cc);close(t['contribution'],w*cc if cc is not None else 0);terms_checked+=1
 if conditional is not None and joint.is_finite():close(joint,ld+conditional)
 scores[key]={'ORIGINAL_PATTERN':joint,'ORIGINAL_FREQUENCY':freq,'LENGTH_ONLY':ld}

def inference(ds):
 finite=[v for v in ds.values() if v.is_finite()]
 if not finite:return dict(scorable=False,nearest=[],prediction=None,minimum=None)
 low=min(finite);near=sorted(k for k,v in ds.items() if v.is_finite() and abs(v-low)<=D('1e-12'));return dict(scorable=True,nearest=near,prediction=near[0] if len(near)==1 else None,minimum=low)
def compare_infer(saved,expected,ds):
 for key in ['scorable','nearest','prediction']:assert saved[key]==expected[key]
 close(saved['minimum'],expected['minimum']);assert set(saved['distances'])==set(ds)
 for k,v in ds.items():close(saved['distances'][k],v)
def calibration(rows):
 if not all(r['closed']['scorable'] and r['absent']['scorable'] for r in rows):return False,'support_or_count_failure',None,None,None
 if not all(r['closed']['prediction']==r['truth'] for r in rows):return False,'closed_rank_failure',None,None,None
 hi=max(r['closed']['minimum'] for r in rows);lo=min(r['absent']['minimum'] for r in rows)
 if not (hi.is_finite() and lo.is_finite() and hi+D('1e-12')<lo):return False,'no_strict_distance_separation',None,hi,lo
 return True,'strict_calibration_separation',(hi+lo)/2,hi,lo

def summary(rows,cal):
 threshold=cal[2]
 def accept(i):return threshold is not None and i['prediction'] is not None and i['minimum']<=threshold
 n=len(rows);sc=sum(r['closed']['scorable'] for r in rows);correct=sum(r['closed']['prediction']==r['truth'] for r in rows);ac=sum(accept(r['closed']) and r['closed']['prediction']==r['truth'] for r in rows);aw=sum(accept(r['closed']) and r['closed']['prediction']!=r['truth'] for r in rows);fa=sum(accept(r['absent']) for r in rows);conf=Counter((r['truth'],r['closed']['prediction'] or ('unscorable' if not r['closed']['scorable'] else 'tie')) for r in rows)
 return dict(queries=n,scorable=sc,unique_correct=correct,accepted_correct=ac,accepted_wrong=aw,unaccepted=n-ac-aw,absent_false_accepts=fa,confusion=[dict(truth=a,predicted=b,count=c) for (a,b),c in sorted(conf.items())],pass_gate=cal[0] and n==32 and sc==32 and ac==32 and aw==0 and fa==0)
result=load('results/E061/v1/results.json');expected_configs={}
for batch in ['B055','B057']:
 for panel,vs in panels.items():
  assigned=dict(zip(languages,vs))
  for method in ['ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY']:
   key=batch+'|'+panel+'|'+method;cfg=result['configurations'][key];rows=[]
   for qid,q in sorted(queries.items()):
    if q['batch']!=batch or q['view']!=assigned[q['truth']]:continue
    ds={l:scores[qid+'>>'+v][method] for l,v in assigned.items()};absent={l:v for l,v in ds.items() if l!=q['truth']};r=dict(query_id=qid,truth=q['truth'],book=q['book'],role=q['role'],block=q['block'],closed=inference(ds),absent=inference(absent));saved=cfg['rows'][len(rows)]
    for name in ['query_id','truth','book','role','block']:assert r[name]==saved[name]
    compare_infer(saved['closed'],r['closed'],ds);compare_infer(saved['absent'],r['absent'],absent);rows.append(r)
   assert len(rows)==len(cfg['rows'])==48;cr=[r for r in rows if r['role']=='calibration'];ev=[r for r in rows if r['role']=='evaluation'];cal=calibration(cr);assert cfg['calibration']['pass_gate']==cal[0] and cfg['calibration']['reason']==cal[1];close(cfg['calibration']['threshold'],cal[2])
   if cal[3] is not None:close(cfg['calibration']['max_known'],cal[3]);close(cfg['calibration']['min_absent'],cal[4])
   assert cfg['calibration_summary']==summary(cr,cal) and cfg['evaluation_summary']==summary(ev,cal);assert cfg['by_language']=={l:summary([r for r in ev if r['truth']==l],cal) for l in languages};assert cfg['by_book']=={b:summary([r for r in ev if r['book']==b],cal) for b in ['NUM','DEU']};expected_configs[key]=rows
agreement=[]
for batch in ['B055','B057']:
 for panel in panels:
  for role in ['calibration','evaluation']:
   a={r['query_id']:r for r in expected_configs[batch+'|'+panel+'|ORIGINAL_PATTERN'] if r['role']==role};b={r['query_id']:r for r in expected_configs[batch+'|'+panel+'|LENGTH_ONLY'] if r['role']==role};agreement.append(dict(batch=batch,panel=panel,role=role,queries=len(a),same_unique=sum(a[k]['closed']['prediction'] is not None and a[k]['closed']['prediction']==b[k]['closed']['prediction'] for k in a),both_unresolved=sum(a[k]['closed']['prediction'] is None and b[k]['closed']['prediction'] is None for k in a),different_or_one_unresolved=[k for k in a if a[k]['closed']['prediction']!=b[k]['closed']['prediction']]))
assert agreement==result['pattern_length_agreement'] and len(result['configurations'])==24 and result['original_module_features']==200 and result['original_distance_pairs']==len(pairs) and not result['native_text_accessed'] and not result['original_dataset_replication']
manifest=load('results/E061/v1/runtime_manifest.json')
for p,h in manifest['hashes'].items():assert sha(p)==h
assert manifest['original_module_sha256']==sha('data/interim/E060_runtime/ProbDist.pm');proc=load('results/E061/v1/process.json');assert proc['returncode']==0 and proc['seconds']<60 and proc['args'][0]==reg['perl'];assert sha('results/E061/v1/module.stdout')==proc['stdout_sha256'] and sha('results/E061/v1/module.stderr')==proc['stderr_sha256'] and not (ROOT/'results/E061/v1/module.stderr').read_bytes()
stream=io.StringIO();suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(n) for n in ['tests.test_original_metric_controls','tests.test_hk_measurement_reference']]);test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(ROOT/'results/E061/v1/test_output.txt').write_text(stream.getvalue(),encoding='utf-8');assert test.wasSuccessful();v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),source_word_entries=word_count,features=200,pairs=len(pairs),length_terms=terms_checked,numeric_checks=checks,decimal_precision=50,query_decisions=1152,long_excluded=long_exclusions,tests=test.testsRun,verifier_sha256=sha('tools/verify_original_metric_controls.py'),native_text_accessed=False);dump(ROOT/'results/E061/v1/validation.json',v);print(v)
