"""One E076 job: independent starting requests and complete string-bag replay."""
import sys,json,gzip,random,time,copy
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump
from tools.replay_bag_search_v3 import replay
name=sys.argv[1];out=ROOT/'results/E076/v1';manifest=load(out/'manifest.json');job=next(r for r in manifest['jobs'] if r['name']==name);output=out/'replay'/f'{name}.json';assert not output.exists();started=time.perf_counter();v=job['view'];request=load(job['request']);original=load(f'results/E071/v1/request_{v}.json');a=original['alphabet'];k=len(a);pc=Counter();cc=Counter();index={c:i for i,c in enumerate(a)}
for w in original['fit_words']:
 for c in w['word']:pc[index[c]]+=w['count']
for b in original['cipher_bags']:
 for i,n in b['counts']:cc[i]+=n*b['weight']
keys=[];part=None
if job['arm']=='U':
 for start in range(4):
  key=list(range(k))
  if start:random.Random(67000+10*original['view_index']+start).shuffle(key)
  else:
   for i,j in zip(sorted(range(k),key=lambda i:(-cc[i],i)),sorted(range(k),key=lambda i:(-pc[i],i))):key[i]=j
  prior=json.loads(gzip.decompress((ROOT/f'results/E072/v1/search_{v}_{start}.json.gz').read_bytes()));assert key==prior['initial_key'];keys.append(key)
else:
 assert job['arm']=='C' and v=='HE_FINAL';branch=job['branch'];cipher=next(r for r in load('results/E075/v1/candidate_sets.json') if r['view']=='HE_FINAL')['sets'][branch];plain=[i for i,c in enumerate(a) if ord(c) in [1498,1501,1503,1507,1509]];part=dict(cipher=cipher,plain=plain)
 for start in range(4):
  key=[None]*k;rng=random.Random(76000+10*branch+start)
  for left,right in [(cipher,plain),([i for i in range(k) if i not in cipher],[i for i in range(k) if i not in plain])]:
   if start:dest=right[:];rng.shuffle(dest);pairs=zip(left,dest)
   else:pairs=zip(sorted(left,key=lambda i:(-cc[i],i)),sorted(right,key=lambda i:(-pc[i],i)))
   for i,j in pairs:key[i]=j
  assert sorted(key)==list(range(k)) and {key[i] for i in cipher}==set(plain);keys.append(key)
expected=copy.deepcopy(original);expected['settings']['steps']=50000
for b in expected['cipher_bags']:b['weight']=1
expected.update(initial_keys=keys,partition=part);assert request==expected
results=[]
for start in range(4):
 process=next(r for r in manifest['processes'] if r['job']==name and r['start']==start);assert process['exit_code']==0 and process['output_sha256']==sha(process['output']);result=json.loads(gzip.decompress((ROOT/process['output']).read_bytes()));assert result['view']==v and result['start']==start
 if part is not None:assert {result['final_key'][i] for i in part['cipher']}==set(part['plain'])
 results.append(result)
counts=replay(request,results);dump(output,dict(status='pass',job=name,request_sha256=sha(job['request']),verifier_sha256=sha('tools/verify_constrained_search_job.py'),replay_sha256=sha('tools/replay_bag_search_v3.py'),counts=counts,seconds=time.perf_counter()-started));print(json.dumps(dict(job=name,status='pass',counts=counts)),flush=True)
