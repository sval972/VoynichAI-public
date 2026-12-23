from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
from fractions import Fraction
import sys,json,gzip,math,itertools,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E184/v1');r=load('data/metadata/E184_preregistration.json');assert not (O/'validation.json').exists() and sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest','tests.test_allocation_expectation','tests.test_page_allocation_controls','tests.test_prequential_cache'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 34 tests' in q.stderr
cases=load(O/'cases.json');assert cases[:5]==load('results/E181/v1/cases.json') and [c['name'] for c in cases[5:]]==['unequal_pages','two_folds','rare_base','trinary'];caseby={c['name']:c for c in cases};values=defaultdict(list);indexsets=defaultdict(set);maximum=0.;allocations=0;started=time.perf_counter()
def near(a,b):
 global maximum
 if isinstance(a,dict):assert set(a)==set(b);[near(a[k],b[k]) for k in a]
 elif isinstance(a,list):assert len(a)==len(b);[near(x,y) for x,y in zip(a,b)]
 elif isinstance(a,float):d=abs(a-b);maximum=max(maximum,d);assert d<=1e-10,(a,b,d)
 else:assert a==b

def score(rows,index):
 counts=Counter((rows[i]['page'],rows[j]['token']) for i,j in enumerate(index));sizes=Counter((z['page'],len(z['token'])) for z in rows);pages={z['page']:(z['folio_group'],z['fold']) for z in rows};bases={(z['fold'],z['token']):z['base_nll_bits'] for z in rows};parts=defaultdict(list);chars=Counter()
 for z in rows:chars[z['page']]+=len(z['token'])
 for (p,L),n in sizes.items():parts[p].extend(math.log2(20+j) for j in range(n))
 for (p,w),n in counts.items():
  b=bases[pages[p][1],w];parts[p].append(b-math.log2(20));parts[p].extend(-math.log2(j)-math.log1p(20*2**-b/j)/math.log(2) for j in range(1,n))
 pagebits={p:math.fsum(parts[p]) for p in pages};gchars=Counter();gbits=defaultdict(list)
 for p,b in pagebits.items():g=pages[p][0];gchars[g]+=chars[p];gbits[g].append(b)
 leaf={g:math.fsum(b)/gchars[g] for g,b in gbits.items()};return dict(page_nll_bits=pagebits,folio_bits_per_character=leaf,folio_weighted_bits=math.fsum(leaf.values())/len(leaf),character_weighted_bits=math.fsum(pagebits.values())/sum(chars.values()))
for source in ('results/E181/v1/allocation_ledger.jsonl.gz',(O/'extra_allocation_ledger.jsonl.gz').as_posix()):
 with gzip.open(source,'rt',encoding='utf-8') as f:
  for line in f:
   z=json.loads(line);c=caseby[z['case']];rows=c['slots'];index=z['donor_indices'];scope=z['scope'];assert scope in ('physical_group','development_fold') and sorted(index)==list(range(len(rows)))
   for i,j in enumerate(index):assert len(rows[i]['token'])==len(rows[j]['token']) and rows[i]['fold']==rows[j]['fold'] and (scope!='physical_group' or rows[i]['folio_group']==rows[j]['folio_group'])
   assigned=tuple(rows[j]['token'] for j in index);key=c['name'],scope;assert assigned not in indexsets[key];indexsets[key].add(assigned);s=score(rows,index);near(z['score'],s);assert z['allocation']==len(values[key]);values[key].append(s);allocations+=1
assert allocations==5512 and [len(values[n,s]) for n in ('unequal_pages','two_folds','rare_base','trinary') for s in ('physical_group','development_fold')]==[56,56,36,36,16,70,90,90]
results=load(O/'case_results.json');assert len(results)==18;pmfcache={};marginals=0;maxmean=0.
for z in results:
 rows=caseby[z['case']]['slots'];a=z['analytic'];v=values[z['case'],z['scope']];ref={k:{j:math.fsum(s[k][j] for s in v)/len(v) for j in v[0][k]} for k in ('page_nll_bits','folio_bits_per_character')};ref.update({k:math.fsum(s[k] for s in v)/len(v) for k in ('folio_weighted_bits','character_weighted_bits')});ref['total_nll_bits']=math.fsum(ref['page_nll_bits'].values());near(z['exhaustive_mean'],ref);assert z['allocations']==len(v)
 for m in a['marginal_terms']:
  p=m['page'];word=m['word'];scope=z['scope'];items=[x for x in rows if [x['folio_group'] if scope=='physical_group' else x['fold'],len(x['token'])]==m['stratum']];N=len(items);K=sum(x['token']==word for x in items);n=sum(x['page']==p for x in items);assert (N,K,n)==(m['N'],m['K'],m['n']);key=N,K,n
  if key not in pmfcache:
   counts=Counter(sum(i<K for i in subset) for subset in itertools.combinations(range(N),n));total=sum(counts.values());pmfcache[key]={k:Fraction(c,total) for k,c in counts.items()}
  weights=pmfcache[key];assert sum(weights.values(),Fraction(0))==1;mean=sum((k*prob for k,prob in weights.items()),Fraction(0));assert mean==Fraction(n*K,N);near(m['hypergeometric_mean_count'],float(mean));b=next(x['base_nll_bits'] for x in items if x['token']==word);factor={0:0.}
  for count in weights:
   if count:factor[count]=math.fsum([b-math.log2(20)]+[-math.log2(j)-math.log1p(20*2**-b/j)/math.log(2) for j in range(1,count)])
  expected=math.fsum(float(prob)*factor[count] for count,prob in weights.items());near(m['expected_count_factor_nll_bits'],expected);marginals+=1
 near({k:a[k] for k in ref},ref);assert a['scope']==z['scope'] and a['mean_only_not_variance_or_tail'];diffs=[abs(a[k][j]-z['exhaustive_mean'][k][j]) for k in ('page_nll_bits','folio_bits_per_character') for j in ref[k]]+[abs(a[k]-z['exhaustive_mean'][k]) for k in ('folio_weighted_bits','character_weighted_bits','total_nll_bits')];d=max(diffs);assert z['maximum_difference']==d and z['prediction_pass']==(d<=1e-10);maxmean=max(maxmean,d)
s=load(O/'summary.json');assert s==dict(comparisons=18,original_allocations=5062,extra_allocations=450,total_allocations=5512,maximum_mean_difference=maxmean,all_predictions_pass=all(z['prediction_pass'] for z in results),manuscript_content_parsed=False,mean_only_not_variance_or_tail=True);prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=34,allocations_independently_verified=5512,mean_comparisons_verified=18,marginal_terms_verified=marginals,combinatorial_distributions_verified=len(pmfcache),maximum_independent_difference=maximum,prior_unique_hash_checks=len(prior),manuscript_content_parsed=False,mean_only_not_variance_or_tail=True));print(load(O/'validation.json'))
