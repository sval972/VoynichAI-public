"""E082 independently reconstruct a control request, then replay all four starts."""
import sys,json,gzip,random,time,copy
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz
from tools.replay_bag_search_v3 import replay
name=sys.argv[1];out=ROOT/'results/E082/v1';m=load(out/'manifest.json');job=next(r for r in m['jobs'] if r['name']==name);dest=out/'replay'/f'{name}.json';assert not dest.exists();started=time.perf_counter();v=job['view'];req=load(job['request']);original=load(f'results/E071/v1/request_{v}.json');rows=readgz(out/f'estimation_{name}.jsonl.gz');a=original['alphabet'];k=len(a);cc=Counter(ord(ch)-0xE000 for r in rows for ch in r['ciphertext']);pc=Counter();bagcount=Counter(tuple(sorted(Counter(ord(ch)-0xE000 for ch in r['ciphertext']).items())) for r in rows)
for r in original['fit_words']:
 for ch in r['word']:pc[a.index(ch)]+=r['count']
keys=[]
for start in range(4):
 key=list(range(k))
 if start:random.Random(67000+10*job['view_index']+start).shuffle(key)
 else:
  for i,j in zip(sorted(range(k),key=lambda i:(-cc[i],i)),sorted(range(k),key=lambda i:(-pc[i],i))):key[i]=j
 keys.append(key)
expected=copy.deepcopy(original);expected['settings']['steps']=50000;expected['cipher_bags']=[dict(counts=[list(t) for t in b],weight=1) for b in sorted(bagcount)];expected.update(initial_keys=keys,partition=None);assert expected==req and keys==load(f'results/E076/v1/request_U_{v}.json')['initial_keys'];results=[]
for start in range(4):
 rec=next(r for r in m['processes'] if r['job']==name and r['start']==start);assert rec['exit_code']==0 and sha(rec['output'])==rec['output_sha256'];r=json.loads(gzip.decompress((ROOT/rec['output']).read_bytes()));assert r['view']==v and r['start']==start;results.append(r)
counts=replay(req,results);dump(dest,dict(status='pass',job=name,request_sha256=sha(job['request']),verifier_sha256=sha('tools/verify_redistribution_job.py'),replay_sha256=sha('tools/replay_bag_search_v3.py'),counts=counts,seconds=time.perf_counter()-started));print(dict(job=name,status='pass',counts=counts),flush=True)
