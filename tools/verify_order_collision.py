"""Independent E081 permutation, adjacency, initialization and prediction checks."""
import sys,json,random,hashlib,io,unittest
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E081/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E081_preregistration.json');start=load(out/'started.json');assert reg['frozen_utc']<start['created_utc']<load(out/'completed.json')['created_utc']
for p,h in {**reg['input_hashes'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256'],'tools/run_order_collision.py':start['runner_sha256'],'src/statistics/order_collision.py':start['module_sha256']}.items():assert sha(p)==h
selected={r['view']:r for r in load('results/E076/v1/selected_keys.json')['rows'] if r['arm']=='U'};certs=[];perms=[];preds=[];checks=0
for vi,v in enumerate(['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']):
 rows=readgz(f'results/E071/v1/estimation_{v}.jsonl.gz');original=load(f'results/E071/v1/request_{v}.json');ref=load(f'results/E076/v1/request_U_{v}.json');a=original['alphabet'];key=selected[v]['key'];k=len(a);lex=defaultdict(list);pc=Counter()
 for w in original['fit_words']:
  count=Counter(w['word']);vec=tuple(count[ch] for ch in a);lex[vec].append((w['count'],w['word']))
  for ch,n in count.items():pc[a.index(ch)]+=n*w['count']
 lex={vec:[w for n,w in sorted(values,key=lambda x:(-x[0],x[1]))] for vec,values in lex.items()};original_letters=Counter(ch for r in rows for ch in r['ciphertext'])
 for rep in range(1,10):
  order=list(range(3000));random.Random(81000+100*vi+rep).shuffle(order);rr=[rows[i] for i in order];assert sorted(order)==list(range(3000));perms.append(dict(view=v,repetition=rep,order=order,token_ids=[r['token_id'] for r in rr]));letter=Counter(ch for r in rr for ch in r['ciphertext']);assert letter==original_letters
  counts=Counter(tuple(sorted(Counter(ord(ch)-0xE000 for ch in r['ciphertext']).items())) for r in rr);bags=[dict(counts=[list(t) for t in b],weight=n) for b,n in sorted(counts.items())];assert bags==original['cipher_bags'];initial=[]
  for s in range(4):
   ik=list(range(k))
   if s:random.Random(67000+10*vi+s).shuffle(ik)
   else:
    cipher=sorted(range(k),key=lambda i:(-letter[chr(0xE000+i)],i));plain=sorted(range(k),key=lambda i:(-pc[i],i))
    for i,j in zip(cipher,plain):ik[i]=j
   initial.append(ik)
  q={**original,'settings':{**original['settings'],'steps':50000},'cipher_bags':[dict(counts=b['counts'],weight=1) for b in bags],'initial_keys':initial,'partition':None};assert q==ref;can=json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8');refcan=json.dumps(ref,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8');assert can==refcan
  retained={}
  for field,name in [('token_id','identity'),('ciphertext','word_value')]:
   edges1=Counter((rows[i][field],rows[i+1][field]) for i in range(2999));edges2=Counter((rr[i][field],rr[i+1][field]) for i in range(2999));retained[name+'_retained']=sum(min(n,edges2[e]) for e,n in edges1.items())
  pp=[];hittypes={}
  for r in rr:
   ct=Counter(ord(ch)-0xE000 for ch in r['ciphertext']);vec=[0]*k
   for i,n in ct.items():vec[key[i]]+=n
   cs=lex.get(tuple(vec),[]);prediction=cs[0] if cs else '<UNK>';pp.append(dict(view=v,repetition=rep,token_id=r['token_id'],prediction=prediction,hit=bool(cs),correct=bool(cs) and prediction==r['target']));hittypes[tuple(sorted(ct.items()))]=bool(cs);checks+=1
  preds+=pp;certs.append(dict(view=v,repetition=rep,tokens=3000,moved=sum(i!=j for i,j in enumerate(order)),adjacent_positions=2999,**retained,occurrence_bags_identical=True,initial_keys_identical=initial==ref['initial_keys'],canonical_request_sha256=hashlib.sha256(can).hexdigest(),reference_canonical_sha256=hashlib.sha256(refcan).hexdigest(),bag_types=len(bags),occurrence_hits=sum(r['hit'] for r in pp),correct_words=sum(r['correct'] for r in pp),type_hits=sum(hittypes.values())))
  assert sum(hittypes.values())==selected[v]['type_hits']
  priorrow=next(r for r in load('results/E076/v1/evaluation.json') if r['view']==v and r['arm']=='U' and r['selected'] and r['stage']=='estimation');assert priorrow['counts']['correct']==sum(r['correct'] for r in pp) and priorrow['counts']['bag_hit']==sum(r['hit'] for r in pp)
assert certs==load(out/'certificates.json') and perms==readgz(out/'permutations.jsonl.gz') and preds==readgz(out/'predictions.jsonl.gz')
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_order_collision');stream=io.StringIO();t=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue());assert t.wasSuccessful();dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_order_collision.py'),tests=t.testsRun,prior_unique_hash_checks=len(prior),certificates=len(certs),token_permutation_checks=len(preds),candidate_count_vector_checks=checks,initial_keys_reconstructed=144,optimizer_executions=0,main_holdout_used=False));print(load(out/'validation.json'))
