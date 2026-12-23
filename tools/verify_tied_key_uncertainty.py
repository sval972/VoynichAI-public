"""Independent E077 count-vector and pooling verification."""
import sys,json,gzip,io,unittest
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E077/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E077_preregistration.json');m=load(out/'manifest.json');pools=load(out/'pools.json');assert reg['frozen_utc']<pools['frozen_utc']<m['created_utc']
for p,h in {**reg['input_hashes'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256'],'tools/run_tied_key_uncertainty.py':m['runner_sha256'],'src/statistics/tied_key_uncertainty.py':m['module_sha256'],'data/metadata/E077_preregistration.json':m['registration_sha256'],str(out/'pools.json'):m['pool_sha256']}.items():assert sha(p)==h,p
sel=load('results/E076/v1/selected_keys.json')['rows'];jobs=load('results/E076/v1/manifest.json')['jobs'];truth={r['view']:r for r in load('results/E076/v1/evaluation_keys.json')};expected_pools=[];symbols=[];predictions=[];summary=[];blocks=[];candidate_checks=0
for selected in sel:
 arm,v=selected['arm'],selected['view'];rr=[]
 for job in jobs:
  if job['arm']==arm and job['view']==v:
   for start in range(4):
    r=json.loads(gzip.decompress((ROOT/f"results/E076/v1/search_{job['name']}_{start}.json.gz").read_bytes()));rr.append((r['final_score'],tuple(r['final_key']),job['name'],start))
 maxscore=max(r[0] for r in rr);tied=[r for r in rr if r[0]==maxscore];keys=sorted({r[1] for r in tied});kp=[dict(key=list(k),runs=[dict(job=r[2],start=r[3]) for r in tied if r[1]==k]) for k in keys];expected_pools.append(dict(arm=arm,view=v,best_score=maxscore,total_runs=len(rr),tied_runs=len(tied),primary=selected['key'],keys=kp))
 req=load(f'results/E071/v1/request_{v}.json');a=req['alphabet'];k=len(a);vocab={r['word'] for r in req['fit_words']};d=defaultdict(list)
 for r in req['fit_words']:
  count=Counter(r['word']);d[tuple(count[ch] for ch in a)].append((r['count'],r['word']))
 d={vec:[w for n,w in sorted(values,key=lambda t:(-t[0],t[1]))] for vec,values in d.items()};tkey=truth[v]['cipher_to_plain_indices'];sets=[sorted({key[i] for key in keys}) for i in range(k)]
 symbols.append(dict(arm=arm,view=v,pool_keys=len(keys),tied_runs=len(tied),true_key_in_pool=tuple(tkey) in keys,stable_symbols=sum(len(s)==1 for s in sets),variable_symbols=sum(len(s)>1 for s in sets),stable_wrong_symbols=sum(len(s)==1 and s[0]!=t for s,t in zip(sets,tkey)),mappings=[dict(cipher_index=i,plain_indices=s,plain_symbols=[a[j] for j in s],true_index=tkey[i]) for i,s in enumerate(sets)]))
 for stage in ['estimation','evaluation']:
  rows=[]
  for r in readgz(f'results/E076/v1/{stage}_{v}.jsonl.gz'):
   count=Counter(ord(ch)-0xE000 for ch in r['ciphertext']);cs=[]
   for key in keys:
    vec=[0]*k
    for i,n in count.items():vec[key[i]]+=n
    cs.append(d.get(tuple(vec),[]));candidate_checks+=1
   freq=[c[0] if c else '<UNK>' for c in cs];primary=freq[keys.index(tuple(selected['key']))];consensus=freq[0] if freq[0]!='<UNK>' and all(w==freq[0] for w in freq) else '<UNK>';singleton=cs[0][0] if all(len(c)==1 for c in cs) and all(c==cs[0] for c in cs) else '<UNK>'
   rows.append(dict(arm=arm,view=v,stage=stage,token_id=r['token_id'],book=r['book'],block=r['block'],target=r['target'],candidates=cs,union_candidates=sorted(set().union(*map(set,cs))),outputs=dict(primary=primary,consensus=consensus,singleton=singleton)))
  predictions+=rows
  def stats(subset,policy):
   correct=wrong=abstain=0;outside=inside_union=other=0
   for r in subset:
    w=r['outputs'][policy]
    if w=='<UNK>':abstain+=1
    elif w==r['target']:correct+=1
    else:
     wrong+=1
     if r['target'] not in vocab:outside+=1
     elif r['target'] in r['union_candidates']:inside_union+=1
     else:other+=1
   return dict(n=len(subset),emitted=correct+wrong,correct=correct,wrong=wrong,abstained=abstain,errors=dict(target_outside_vocabulary=outside,target_in_union=inside_union,target_in_vocabulary_not_union=other))
  for policy in ['primary','consensus','singleton']:
   summary.append(dict(arm=arm,view=v,stage=stage,policy=policy,**stats(rows,policy)))
   for book,block in sorted({(r['book'],r['block']) for r in rows}):blocks.append(dict(arm=arm,view=v,stage=stage,policy=policy,book=book,block=block,**stats([r for r in rows if r['book']==book and r['block']==block],policy)))
assert pools['rows']==expected_pools;assert symbols==load(out/'symbols.json');assert predictions==readgz(out/'predictions.jsonl.gz');assert summary==load(out/'summary.json');assert blocks==load(out/'blocks.json')
old=[r for r in readgz('results/E076/v1/predictions.jsonl.gz') if r['selected'] and r['arm']!='O'];lookup={(r['arm'],r['view'],r['stage'],r['token_id']):r for r in old};assert len(lookup)==len(predictions)
for r in predictions:assert r['outputs']['primary']==lookup[(r['arm'],r['view'],r['stage'],r['token_id'])]['prediction']
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_tied_key_uncertainty');stream=io.StringIO();t=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue());assert t.wasSuccessful()
dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_tied_key_uncertainty.py'),tests=t.testsRun,prior_unique_hash_checks=len(prior),pools=len(pools['rows']),predictions=len(predictions),candidate_count_vector_checks=candidate_checks,summary_rows=len(summary),block_rows=len(blocks),primary_crosschecks=len(lookup),main_holdout_used=False));print(load(out/'validation.json'))
