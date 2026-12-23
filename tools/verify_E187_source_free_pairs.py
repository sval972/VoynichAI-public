from pathlib import Path
import sys,itertools,json,subprocess
from fractions import Fraction
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E187/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E187_preregistration.json')
for p,h in {**r['code'],**r['inputs']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest','tests.test_literal_pair_allocation'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 12 tests' in q.stderr;prior=prior_checks();cases={'between_lines':['aaaa','bbbb'],'mixed_lines':['abab','baba'],'ordered_line':['aabbab'],'singleton_immobile':[['aa'],['a','a'],['bb']],'unequal_lines':['aba','babab'],'two_pages':['aaaa','bbbb','abba']};summary=load(O/'summary.json');total=0;meanchecks=0;linechecks=0
for name,lines in cases.items():
 rows=[];linepositions=[]
 for j,words in enumerate(lines):
  positions=[];page='P2' if name=='two_pages' and j==2 else 'P1'
  for i,w in enumerate(words):positions.append(len(rows));rows.append(dict(page=page,locus_id=f'{page}.L{j+1}',token_index=i,token=w,length=len(w),role='single' if len(words)==1 else 'first' if i==0 else 'last' if i==len(words)-1 else 'interior'))
  linepositions.append(positions)
 assert rows==load(O/(name+'_rows.json'))
 def score(ids):
  words=[rows[i]['token'] for i in ids];allcount=sum(words[i]==words[j] for positions in linepositions for i,j in itertools.combinations(positions,2));adjcount=sum(words[positions[t]]==words[positions[t+1]] for positions in linepositions for t in range(len(positions)-1));return dict(all_pairs=allcount,adjacent=adjcount,adjacent_slots=sum(max(0,len(p)-1) for p in linepositions),all_pair_slots=sum(len(p)*(len(p)-1)//2 for p in linepositions))
 observed=score(list(range(len(rows))))
 for scope in ('page','line'):
  strata={}
  for i,a in enumerate(rows):strata.setdefault((a['page'] if scope=='page' else a['locus_id'],a['length'],a['role']),[]).append(i)
  groups=list(strata.values());where={i:tuple(s) for s in groups for i in s};probabilities={}
  def prob(i,j):
   a,b=where[i],where[j];key=(a,b)
   if key not in probabilities:
    alternatives=[(u,v) for u in a for v in b if a!=b or u!=v];probabilities[key]=Fraction(sum(rows[u]['token']==rows[v]['token'] for u,v in alternatives),len(alternatives))
   return probabilities[key]
  exact={k:Fraction(0) for k in ('all_pairs','adjacent')}
  for positions in linepositions:
   for i,j in itertools.combinations(positions,2):exact['all_pairs']+=prob(i,j)
   for i,j in zip(positions,positions[1:]):exact['adjacent']+=prob(i,j)
  saved=load(O/(name+'_'+scope+'_allocations.json'));reconstructed=[]
  for choices in itertools.product(*(list(itertools.permutations(s)) for s in groups)):
   ids=list(range(len(rows)))
   for s,permuted in zip(groups,choices):
    for i,j in zip(s,permuted):ids[i]=j
   assert sorted(ids)==list(range(len(rows)))
   for i,j in enumerate(ids):assert where[i]==where[j]
   reconstructed.append(dict(indices=ids,scores=score(ids)))
  assert saved==reconstructed;z=next(z for z in summary['results'] if z['case']==name and z['scope']==scope);assert z['observed']==observed and z['strata']==groups and z['allocations']==len(saved);assert z['word_movable_slots']==sum(len(s) for s in groups if len(set(rows[i]['token'] for i in s))>1)
  for k,m in exact.items():
   representation=dict(numerator=m.numerator,denominator=m.denominator,value=float(m));assert z['expected'][k]==representation and z['exhaustive_means'][k]==representation and Fraction(sum(v['scores'][k] for v in saved),len(saved))==m and z['mean_predictions'][k];meanchecks+=1
  if scope=='line':assert z['line_all_pair_invariant'] and all(v['scores']['all_pairs']==observed['all_pairs'] for v in saved);linechecks+=len(saved)
  else:assert z['line_all_pair_invariant'] is None
  total+=len(saved)
assert total==553 and meanchecks==24 and summary['source_free_only'] and summary['all_predictions_pass'] and all(summary['predictions'].values());assert summary['occurrence_allocations']==total and summary['mean_comparisons']==24
between=next(z for z in summary['results'] if z['case']=='between_lines' and z['scope']=='page');mixed=next(z for z in summary['results'] if z['case']=='mixed_lines' and z['scope']=='line');assert Fraction(between['observed']['all_pairs'])>Fraction(between['expected']['all_pairs']['numerator'],between['expected']['all_pairs']['denominator']);assert Fraction(mixed['observed']['adjacent'])<Fraction(mixed['expected']['adjacent']['numerator'],mixed['expected']['adjacent']['denominator']);dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=12,occurrence_allocations_verified=total,exact_mean_comparisons=meanchecks,line_invariant_allocations=linechecks,prior_unique_hash_checks=len(prior),source_free_only=True));print(load(O/'validation.json'))
