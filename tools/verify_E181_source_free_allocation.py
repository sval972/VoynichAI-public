from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
from fractions import Fraction
import sys,json,gzip,math,itertools,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E181/v1');r=load('data/metadata/E181_preregistration.json');assert not (O/'validation.json').exists() and sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest','tests.test_prequential_cache','tests.test_page_allocation_controls'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 24 tests' in q.stderr
expected=[]
for name,words in [('leaf_only',list('aaaaaabbbbbb')),('page_local',list('aaabbbaaabbb')),('balanced',list('abababababab')),('mixed_lengths',['a','cc','b','a','dd','b','a','cc','b','a','dd','b']),('single_page_groups',list('aaaaaabbbbbb'))]:expected.append(dict(name=name,slots=[dict(page='p'+str(i//3),folio_group='g'+str(i//3 if name=='single_page_groups' else i//6),fold=0,token=w,base_nll_bits=1.) for i,w in enumerate(words)]))
assert load(O/'cases.json')==expected;results=load(O/'case_results.json');maximum=0.;total_alloc=total_norm=0;started=time.perf_counter()
def near(a,b):
 if isinstance(a,dict):assert set(a)==set(b);[near(a[k],b[k]) for k in a]
 elif isinstance(a,list):assert len(a)==len(b);[near(x,y) for x,y in zip(a,b)]
 elif isinstance(a,float):assert abs(a-b)<=1e-10
 else:assert a==b

def probability(rows):
 pages={z['page'] for z in rows};probabilities={}
 for page in pages:
  words=[z['token'] for z in rows if z['page']==page];counts=Counter(words);lengths=Counter(map(len,words));prob=Fraction(1)
  for word,n in counts.items():
   for j in range(n):prob*=10+j
  for L,n in lengths.items():
   for j in range(n):prob/=20+j
  probabilities[page]=prob
 return probabilities

def scores(rows):
 p=probability(rows);pageorder=list(dict.fromkeys(z['page'] for z in rows));bits={page:math.log2(p[page].denominator)-math.log2(p[page].numerator) for page in pageorder};groups=list(dict.fromkeys(z['folio_group'] for z in rows));gbpc={g:math.fsum(bits[page] for page in pageorder if next(z['folio_group'] for z in rows if z['page']==page)==g)/sum(len(z['token']) for z in rows if z['folio_group']==g) for g in groups};return dict(page_nll_bits=bits,folio_bits_per_character=gbpc,folio_weighted_bits=math.fsum(gbpc.values())/len(gbpc),character_weighted_bits=math.fsum(bits.values())/sum(len(z['token']) for z in rows)),math.prod(p.values())

def allocations(rows,scope):
 groups=defaultdict(list)
 for i,z in enumerate(rows):groups[(z['folio_group'] if scope=='physical_group' else z['fold'],len(z['token']))].append(i)
 choices=[]
 for group in groups.values():
  words=sorted({rows[i]['token'] for i in group});first=[i for i in group if rows[i]['token']==words[0]];second=[i for i in group if rows[i]['token']!=words[0]];options=[]
  for positions in itertools.combinations(group,len(first)):
   selected=set(positions);A=iter(first);B=iter(second);options.append([(i,next(A) if i in selected else next(B)) for i in group])
  choices.append(options)
 for combination in itertools.product(*choices):
  index=list(range(len(rows)))
  for bucket in combination:
   for i,j in bucket:index[i]=j
  yield index
with gzip.open(O/'allocation_ledger.jsonl.gz','rt',encoding='utf-8') as ledger,gzip.open(O/'normalization_ledger.jsonl.gz','rt',encoding='utf-8') as norms:
 for case,result in zip(expected,results):
  slots=case['slots'];observed,observedprob=scores(slots);assert result['case']==case['name'];near(result['observed'],observed)
  for scope,z in zip(('physical_group','development_fold'),result['scopes']):
   n=tail=0;seen=set()
   for index in allocations(slots,scope):
    row=json.loads(next(ledger));assert row['case']==case['name'] and row['scope']==scope and row['allocation']==n and row['donor_indices']==index and sorted(index)==list(range(12));new=[]
    for i,j in enumerate(index):
     a,b=slots[i],slots[j];assert len(a['token'])==len(b['token']) and a['fold']==b['fold'] and (scope=='development_fold' or a['folio_group']==b['folio_group']);new.append({**a,'token':b['token']})
    key=tuple(z['token'] for z in new);assert key not in seen;seen.add(key);score,prob=scores(new);near(row['score'],score);selected=prob>=observedprob;assert row['in_tail']==selected;tail+=selected;n+=1;total_alloc+=1
   assert z==dict(scope=scope,allocations=n,tail_count=tail,exact_conditional_tail=tail/n)
  mass=Fraction(0);floating=[];N=0
  for words in itertools.product(*[('a','b') if len(z['token'])==1 else ('cc','dd') for z in slots]):
   row=json.loads(next(norms));assert row['case']==case['name'] and row['sequence']==N and row['tokens']==list(words);new=[{**z,'token':w} for z,w in zip(slots,words)];score,prob=scores(new);assert row['reference']==[prob.numerator,prob.denominator];bits=math.log2(prob.denominator)-math.log2(prob.numerator);delta=abs(row['count_nll_bits']-bits);maximum=max(maximum,delta);assert delta<=1e-10 and abs(row['sequential_nll_bits']-bits)<=1e-10;mass+=prob;floating.append(2**-row['count_nll_bits']);N+=1;total_norm+=1
  assert mass==1 and result['normalization_sequences']==4096 and result['exact_mass']==[1,1] and result['approximate_mass']==math.fsum(floating) and abs(result['approximate_mass']-1)<=1e-12;print(dict(case_verified=case['name'],seconds=time.perf_counter()-started),flush=True)
 assert not ledger.readline() and not norms.readline()
assert total_alloc==5062 and total_norm==20480
def tail(name,scope):return next(z['exact_conditional_tail'] for c in results if c['case']==name for z in c['scopes'] if z['scope']==scope)
pred=dict(leaf_only_broad_small_within_group_one=tail('leaf_only','development_fold')<.05 and tail('leaf_only','physical_group')==1,page_local_within_group_small=tail('page_local','physical_group')<.05,balanced_within_group_one=tail('balanced','physical_group')==1,single_page_group_uninformative=tail('single_page_groups','physical_group')==1);s=load(O/'summary.json');assert s['predictions']==pred and s['all_predictions_pass']==all(pred.values()) and s['allocations']==total_alloc and s['normalization_sequences']==total_norm and not s['manuscript_content_parsed'] and not s['semantic_or_historical_claim'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=24,cases_verified=5,unique_allocations_verified=total_alloc,exact_conditional_tails_verified=10,normalization_sequences_verified=total_norm,exact_normalizations_verified=5,maximum_rational_loss_difference=maximum,prior_unique_hash_checks=len(prior),manuscript_content_parsed=False));print(load(O/'validation.json'))
