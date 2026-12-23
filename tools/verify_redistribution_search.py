"""E082 final independent source/permutation, selection and count-vector audit."""
import sys,json,gzip,random,io,unittest
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E082/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E082_preregistration.json');m=load(out/'manifest.json');freeze=load(out/'selected_keys.json');es=load(out/'evaluation_started.json');done=load(out/'completed.json');assert reg['frozen_utc']<m['created_utc']<freeze['frozen_utc']<es['created_utc']<done['created_utc'];assert m['status']=='search_complete' and len(m['processes'])==32 and es['freeze_sha256']==sha(out/'selected_keys.json')
for p,h in {**reg['input_hashes'],**m['hashes'],**m['requests'],**m['control_files'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256']}.items():assert sha(p)==h,p
for r in m['processes']:assert r['exit_code']==0 and sha(r['output'])==r['output_sha256']
allcounts=Counter();source_checks=0;character_positions=0;predictions=[];results=[];expected_selected=[];natural={r['view']:r['key'] for r in load('results/E076/v1/selected_keys.json')['rows'] if r['arm']=='U'}
for job in m['jobs']:
 name=job['name'];v=job['view'];req=load(job['request']);a=req['alphabet'];k=len(a);replay=load(out/'replay'/f'{name}.json');assert replay['status']=='pass' and replay['request_sha256']==sha(job['request']) and replay['verifier_sha256']==sha('tools/verify_redistribution_job.py') and replay['replay_sha256']==sha('tools/replay_bag_search_v3.py');allcounts.update(replay['counts']);original={};generated={}
 for stage,base_seed,source in [('estimation',82000,f'results/E071/v1/estimation_{v}.jsonl.gz'),('evaluation',83000,f'results/E076/v1/evaluation_{v}.jsonl.gz')]:
  rr=readgz(source);original[stage]=rr;chars=''.join(r['ciphertext'] for r in rr);order=list(range(len(chars)));random.Random(base_seed+100*job['view_index']+job['control_index']).shuffle(order);assert order==load(out/f'{stage}_order_{name}.json') and sorted(order)==list(range(len(chars)));permuted=''.join(chars[i] for i in order);lengths=[len(r['ciphertext']) for r in rr];offset=0;gen=[]
  for r,n in zip(rr,lengths):gen.append(dict(token_id=r['token_id'],book=r['book'],block=r['block'],ciphertext=permuted[offset:offset+n]));offset+=n
  assert gen==readgz(out/f'{stage}_{name}.jsonl.gz') and offset==len(chars);assert Counter(chars)==Counter(''.join(r['ciphertext'] for r in gen));assert lengths==[len(r['ciphertext']) for r in gen];assert all(set(r)=={'token_id','book','block','ciphertext'} for r in gen);generated[stage]=gen;source_checks+=len(rr);character_positions+=len(chars)
 rows=[]
 for start in range(4):
  p=out/f'search_{name}_{start}.json.gz';r=json.loads(gzip.decompress(p.read_bytes()));assert r['view']==v and r['start']==start;rows.append(dict(job=name,view=v,control_index=job['control_index'],start=start,key=r['final_key'],type_hits=r['final_score'],output=p.relative_to(ROOT).as_posix(),sha256=sha(p)))
 chosen=min(rows,key=lambda r:(-r['type_hits'],r['start']));expected_selected.append(chosen);keys=[dict(key_source='redistributed',start=r['start'],selected=r['start']==chosen['start'],key=r['key'],score=r['type_hits']) for r in rows]+[dict(key_source='natural',start=None,selected=True,key=natural[v],score=None)];d=defaultdict(list)
 for r in req['fit_words']:
  count=Counter(r['word']);d[tuple(count[ch] for ch in a)].append((r['count'],r['word']))
 d={vec:[w for n,w in sorted(rr,key=lambda t:(-t[0],t[1]))] for vec,rr in d.items()}
 for c in keys:
  for stage in ['estimation','evaluation']:
   for kind,rr in [('redistributed',generated[stage]),('natural',original[stage])]:
    pp=[];types={}
    for r in rr:
     ct=Counter(ord(ch)-0xE000 for ch in r['ciphertext']);vec=[0]*k
     for i,n in ct.items():vec[c['key'][i]]+=n
     cs=d.get(tuple(vec),[]);word=cs[0] if cs else '<UNK>';types[tuple(sorted(ct.items()))]=bool(cs);pp.append(dict(token_id=r['token_id'],book=r['book'],block=r['block'],candidate_count=len(cs),prediction=word,hit=bool(cs),natural_correct=word==r['target'] if kind=='natural' else None))
    metric=dict(tokens=len(rr),bag_types=len(types),occurrence_hits=sum(p['hit'] for p in pp),type_hits=sum(types.values()),unique_hits=sum(p['candidate_count']==1 for p in pp),ambiguous_hits=sum(p['candidate_count']>1 for p in pp),natural_correct=sum(p['natural_correct'] for p in pp) if kind=='natural' else None);header=dict(job=name,view=v,control_index=job['control_index'],key_source=c['key_source'],start=c['start'],selected=c['selected'],stage=stage,text=kind);results.append(dict(**header,**metric));predictions += [dict(**header,**p) for p in pp]
    assert metric['occurrence_hits']==metric['unique_hits']+metric['ambiguous_hits']
    if stage=='estimation' and kind=='redistributed' and c['key_source']=='redistributed':assert metric['type_hits']==c['score']
    if kind=='natural' and c['key_source']=='natural':
     ref=next(r for r in load('results/E076/v1/evaluation.json') if r['arm']=='U' and r['view']==v and r['selected'] and r['stage']==stage);assert [metric[x] for x in ['occurrence_hits','type_hits','natural_correct']]==[ref['counts'][x] for x in ['bag_hit','type_hits','correct']]
assert expected_selected==freeze['rows'];assert results==load(out/'metrics.json') and predictions==readgz(out/'predictions.jsonl.gz');assert len(results)==done['metric_rows'] and len(predictions)==done['prediction_rows'];size=sum(p.stat().st_size for p in out.rglob('*') if p.is_file());assert size<500_000_000
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(x) for x in ['tests.test_redistribution','tests.test_order_collision']]);stream=io.StringIO();t=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue());assert t.wasSuccessful();dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_redistribution_search.py'),tests=t.testsRun,prior_unique_hash_checks=len(prior),source_slot_checks=source_checks,character_permutation_positions=character_positions,prediction_rows=len(predictions),metric_rows=len(results),replay=dict(allcounts),output_bytes_before_validation=size,main_holdout_used=False));print(load(out/'validation.json'),flush=True)
