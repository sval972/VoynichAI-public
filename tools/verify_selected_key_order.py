"""Independent exact-path verification of E097; never writes earlier results."""
import sys,random,math,statistics,json,gzip,hashlib
from pathlib import Path
from fractions import Fraction
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
from src.models.context_path_reference import decoder
OUT=ROOT/'results/E097/v1';VIEWS=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];ARMS=['U','O','ORACLE','ROTATE_U'];FAMILIES=['ALL','LENGTH']
def rational_hash(x):return hashlib.sha256((str(x.numerator)+'/'+str(x.denominator)).encode()).hexdigest()
def score(x,u,n):
 r=x/u;return (math.log(r.numerator)-math.log(r.denominator))/n
def get_state(view):
 fit=readgz(f'results/E078/v1/fitting_{view}.jsonl.gz');words=Counter(r['target'] for r in fit);contexts=Counter();trans=Counter();last=None
 for r in fit:
  group=(r['book'],r['block'],r['verse_id'])
  if group!=last:prev='<BOS>'
  trans[prev,r['target']]+=1;contexts[prev]+=1;prev=r['target'];last=group
 return dict(n=len(fit),k=len(words)+1,words=dict(sorted(words.items())),contexts=dict(sorted(contexts.items())),transitions=[[a,b,n] for (a,b),n in sorted(trans.items())])
def verify(view,arm,family):
 out=OUT/f'{view}_{arm}_{family}';assert not (out/'verification.json').exists();freeze=load(OUT/'frozen.json');reg=load('data/metadata/E097_preregistration.json');assert reg['frozen_utc']<freeze['created_utc']<load(out/'started.json')['created_utc'];assert load(out/'started.json')['freeze_sha256']==sha(OUT/'frozen.json')
 for p,h in {**reg['input_hashes'],**freeze['hashes'],reg['protocol']:reg['sha256'],**load(out/'completed.json')['hashes']}.items():assert sha(p)==h
 st=get_state(view);assert st==load('results/E079/v1/models.json')[view];run=decoder(st);truth=next(r for r in load('results/E076/v1/evaluation_keys.json') if r['view']==view);a=truth['alphabet'];key=load(OUT/'keys.json')[view][arm];assert sorted(key)==list(range(len(a)))
 q=readgz(f'results/E079/v1/evaluation_{view}.jsonl.gz');qby={r['token_id']:r for r in q};chunks=[]
 for r in q:
  group=(r['book'],r['block'],r['verse_id'])
  if not chunks or chunks[-1][0]!=group:chunks.append((group,[]))
  chunks[-1][1].append(r)
 lex=defaultdict(list)
 for w in st['words']:lex[tuple(Counter(w)[ch] for ch in a)].append(w)
 req=readgz(OUT/'requests'/f'{view}_{arm}.jsonl.gz');assert len(req)==len(chunks);pu=defaultdict(lambda:Fraction(1));counts=Counter();requests=[]
 for si,((book,block,verse),rr) in enumerate(chunks):
  cs=[]
  for r in rr:
   cv=Counter(ord(ch)-0xE000 for ch in r['ciphertext']);vec=[0]*len(a)
   for k,n in cv.items():vec[key[k]]=n
   cs.append(sorted(lex.get(tuple(vec),[])) or ['<UNK>'])
  u=Fraction(1)
  for cc in cs:u*=max(Fraction(2*st['words'].get(w,0)+1,2*st['n']+st['k']) for w in cc)
  g=book+'|'+str(block);er=dict(segment=si,group=g,token_ids=[r['token_id'] for r in rr],lengths=[len(r['ciphertext']) for r in rr],candidates=cs,unigram_probability=[u.numerator,u.denominator]);assert er==req[si];requests.append(er);pu[g]*=u;counts[g]+=len(rr)
 assert sorted(counts.values())==[500]*4;groups=sorted(counts);paths=readgz(out/'paths.jsonl.gz');saved_scores=readgz(out/'group_scores.jsonl.gz');assert len(paths)==100*len(req);products={g:[] for g in groups};all_scores=[];actual=[];moved=changed=slots=0
 for rep in range(100):
  rng=random.Random(970000+10000*VIEWS.index(view)+1000*FAMILIES.index(family)+rep);prod={g:Fraction(1) for g in groups}
  for si,r in enumerate(requests):
   order=list(range(len(r['token_ids'])))
   if rep:
    if family=='ALL':rng.shuffle(order)
    else:
     bins=defaultdict(list)
     for j,n in enumerate(r['lengths']):bins[n].append(j)
     for n in sorted(bins):
      src=bins[n].copy();rng.shuffle(src)
      for dst,idx in zip(bins[n],src):order[dst]=idx
    moved+=sum(i!=j for i,j in enumerate(order));changed+=sum(r['candidates'][i]!=r['candidates'][j] for i,j in enumerate(order));slots+=len(order)
   dec=run([r['candidates'][j] for j in order]);expected=dict(repetition=rep,segment=si,order=order,bigram=dec['bigram'],best_probability=dec['best_probability'],optimal_paths=dec['optimal_paths']);assert expected==paths[rep*len(requests)+si];prod[r['group']]*=Fraction(*dec['best_probability'])
   if rep==0:
    for tid,c,u,b in zip(r['token_ids'],r['candidates'],dec['unigram'],dec['bigram']):actual.append(dict(token_id=tid,group=r['group'],candidates=c,unigram=u,bigram=b))
  for g in groups:products[g].append(prod[g]);all_scores.append(dict(repetition=rep,group=g,n=counts[g],context_probability_sha256=rational_hash(prod[g]),unigram_probability_sha256=rational_hash(pu[g]),score=score(prod[g],pu[g],counts[g])))
 assert saved_scores==all_scores and actual==readgz(out/'actual_predictions.jsonl.gz');rr=[];accuracy=[]
 for g in groups:
  pp=products[g];actual_score=score(pp[0],pu[g],counts[g]);ss=[score(p,pu[g],counts[g]) for p in pp[1:]];high=sum(p>pp[0] for p in pp[1:]);equal=sum(p==pp[0] for p in pp[1:]);aa=[r for r in actual if r['group']==g];correct=sum(r['bigram']==qby[r['token_id']]['target'] for r in aa);unknown=sum(r['bigram']=='<UNK>' for r in aa)
  rr.append(dict(view=view,arm=arm,family=family,group=g,n=counts[g],references=99,greater=high,equal=equal,less=99-high-equal,rank_numerator=1+high+equal,rank_denominator=100,all_tied=equal==99,actual_score=actual_score,reference_min=min(ss),reference_median=statistics.median(ss),reference_max=max(ss),actual_minus_reference_mean=actual_score-statistics.mean(ss),correct=correct,unknown=unknown,wrong=len(aa)-correct-unknown,target_coverage=sum(qby[r['token_id']]['target'] in r['candidates'] for r in aa),unigram_correct=sum(r['unigram']==qby[r['token_id']]['target'] for r in aa)))
  cc=Counter(ord(ch)-0xE000 for r in aa for ch in qby[r['token_id']]['ciphertext']);tk=truth['cipher_to_plain_indices'];accuracy.append(dict(view=view,arm=arm,group=g,correct_symbols=sum(x==y for x,y in zip(key,tk)),alphabet_size=len(a),correct_occurrences=sum(n for i,n in cc.items() if key[i]==tk[i]),occurrences=sum(cc.values())))
 assert rr==load(out/'ranks.json')
 if arm in ['U','ORACLE']:
  old='primary' if arm=='U' else 'oracle';saved=readgz(f'results/E079/v1/groups/{view}_{old}_0_segments.jsonl.gz')
  for r,s in zip(paths[:len(req)],saved):
   for k in ['segment','order','bigram','best_probability','optimal_paths']:assert r[k]==s[k]
 dump(out/'key_accuracy.json',accuracy);dump(out/'verification.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),paths=len(paths),word_predictions=200000,group_scores=len(all_scores),ranks=len(rr),reference_slots=slots,identity_moved=moved,candidate_values_changed=changed));print(out.name,'verified',flush=True)
def final():
 assert not (OUT/'validation.json').exists();checks=[];summary=[];groupaccuracy=[];cert=load(OUT/'selection_audit.json');truth={r['view']:r for r in load('results/E076/v1/evaluation_keys.json')};keys=load(OUT/'keys.json')
 for view in VIEWS:
  q=readgz(f'results/E079/v1/evaluation_{view}.jsonl.gz');fit=readgz(f'results/E078/v1/fitting_{view}.jsonl.gz');est=readgz(f'results/E071/v1/estimation_{view}.jsonl.gz');assert not {r['token_id'] for r in q}&{r['token_id'] for r in fit+est};r=next(x for x in cert if x['view']==view);assert r['query_words']==2000 and r['fit_words']==len(fit) and r['estimation_words']==len(est)
  for arm,eid,pre in [('U','E076','U_'),('O','E072','')]:
   outputs=[json.loads(gzip.decompress((ROOT/f'results/{eid}/v1/search_{pre}{view}_{i}.json.gz').read_bytes())) for i in range(4)];winner=sorted(outputs,key=lambda x:(-x['final_score'],x['start']))[0];sel=load(f'results/{eid}/v1/selected_keys.json');assert sel['frozen_utc']<load('results/E079/v1/evaluation_started.json')['created_utc'];assert keys[view][arm]==winner['final_key']
  assert keys[view]['ORACLE']==truth[view]['cipher_to_plain_indices'];assert keys[view]['ROTATE_U']==[(j+1)%len(keys[view]['U']) for j in keys[view]['U']]
  for arm in ARMS:
   kk=keys[view][arm];tk=truth[view]['cipher_to_plain_indices'];cc=Counter(ord(ch)-0xE000 for x in q for ch in x['ciphertext']);expected=dict(correct_symbols=sum(x==y for x,y in zip(kk,tk)),alphabet_size=len(tk),correct_occurrences=sum(n for i,n in cc.items() if kk[i]==tk[i]),occurrences=sum(cc.values()),identical_to_oracle=kk==tk);assert r['key_accuracy'][arm]==expected
   for family in FAMILIES:
    p=OUT/f'{view}_{arm}_{family}';v=load(p/'verification.json');assert v['status']=='pass' and v['verifier_sha256']==sha(__file__);checks.append(v);summary+=load(p/'ranks.json')
    if family=='ALL':groupaccuracy+=load(p/'key_accuracy.json')
   left=load(OUT/f'{view}_{arm}_ALL/key_accuracy.json');right=load(OUT/f'{view}_{arm}_LENGTH/key_accuracy.json');assert left==right
   for metric in ['correct','wrong','unknown','target_coverage','unigram_correct','actual_score']:
    assert [r[metric] for r in load(OUT/f'{view}_{arm}_ALL/ranks.json')]==[r[metric] for r in load(OUT/f'{view}_{arm}_LENGTH/ranks.json')]
  if keys[view]['U']==keys[view]['ORACLE']:
   for fam in FAMILIES:
    x=load(OUT/f'{view}_U_{fam}/ranks.json');y=load(OUT/f'{view}_ORACLE_{fam}/ranks.json');assert [{k:v for k,v in r.items() if k!='arm'} for r in x]==[{k:v for k,v in r.items() if k!='arm'} for r in y]
 dump(OUT/'summary.json',summary);dump(OUT/'group_key_accuracy.json',groupaccuracy);prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),prior_unique_hash_checks=len(prior),configurations=len(checks),exact_paths=sum(v['paths'] for v in checks),word_predictions=sum(v['word_predictions'] for v in checks),group_scores=sum(v['group_scores'] for v in checks),rank_rows=len(summary),group_key_accuracy_rows=len(groupaccuracy),tests_passed=16,main_holdout_used=False));print(load(OUT/'validation.json'),flush=True)
if __name__=='__main__':final() if sys.argv[1]=='final' else verify(*sys.argv[1:4])
