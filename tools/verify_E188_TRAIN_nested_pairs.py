"""E188 independent explicit pair and exact rational conditional audit."""
from pathlib import Path
from fractions import Fraction
import sys,gzip,json,itertools,hashlib,random,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E188/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E188_preregistration.json')
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest','tests.test_literal_pair_allocation','tests.test_E188_pair_contract'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 18 tests' in q.stderr;prior=prior_checks();summary=load(O/'summary.json');folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');pre=load('logs/research_continuation_to_5pct/E188_geometry_preflight_v1.json');cache={};family={};allocations=0;scorechecks=0;meanchecks=0;start=time.perf_counter();views=tuple(f'{w}_{p}' for w in ('ZL','IT') for p in ('strict-v1','uncertain-split-v1','uncertain-join-v1'))
for view in views:
 with gzip.open(f'results/E180/v1/{view}/token_predictions.jsonl.gz','rt',encoding='utf-8') as f:raw=[json.loads(s) for s in f]
 lines={};closed=set();previous=None
 for i,z in enumerate(raw):
  assert split[z['folio_group']]['split']=='train' and z['page'] in split[z['folio_group']]['pages'] and folds[z['folio_group']]==z['fold'] and z['length']==len(z['token']) and z['page']==z['locus_id'].split('.',1)[0]
  line=z['locus_id']
  if line!=previous:
   if previous is not None:closed.add(previous)
   assert line not in closed and z['token_index']==0;lines[line]=[]
  assert z['token_index']==len(lines[line]);lines[line].append(i);previous=line
 rows=[]
 for z in raw:
  positions=lines[z['locus_id']];index=z['token_index'];role='single' if len(positions)==1 else 'first' if index==0 else 'last' if index==len(positions)-1 else 'interior';rows.append(dict(page=z['page'],locus_id=z['locus_id'],token_index=index,token=z['token'],length=len(z['token']),role=role,folio_group=z['folio_group'],fold=z['fold']))
 digest=hashlib.sha256(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode()).hexdigest();assert digest==pre['views'][view]['canonical_sha256'];saved=summary['views'][view];assert saved==load(O/view/'results.json') and saved['canonical_sha256']==digest and saved['slots']==len(rows) and saved['lines']==len(lines) and saved['pages']==len({z['page'] for z in rows});positions=list(lines.values());words=[z['token'] for z in rows];pairs=[(i,j) for line in positions for i,j in itertools.combinations(line,2)];adjpairs=[(i,j) for line in positions for i,j in zip(line,line[1:])]
 def score(ids):
  W=[words[i] for i in ids];return dict(all_pairs=sum(W[i]==W[j] for i,j in pairs),adjacent=sum(W[i]==W[j] for i,j in adjpairs),adjacent_slots=len(adjpairs),all_pair_slots=len(pairs))
 observed=score(list(range(len(rows))));assert saved['observed']==observed
 if digest in cache:
  alias=cache[digest];assert saved['calculation_alias']==alias and saved['scopes']==summary['views'][alias]['scopes'];continue
 assert saved['calculation_alias'] is None;cache[digest]=view
 for scope in ('page','line'):
  groups={}
  for i,z in enumerate(rows):groups.setdefault((z['page'] if scope=='page' else z['locus_id'],z['length'],z['role']),[]).append(i)
  where={i:tuple(p) for p in groups.values() for i in p};prob={}
  def probability(i,j):
   a,b=where[i],where[j];key=tuple(sorted((a,b)))
   if key not in prob:
    if rows[a[0]]['length']!=rows[b[0]]['length']:prob[key]=Fraction(0)
    else:
     denominator=len(a)*len(b) if a!=b else len(a)*(len(a)-1);numerator=sum(words[u]==words[v] for u in a for v in b if a!=b or u!=v);prob[key]=Fraction(numerator,denominator)
   return prob[key]
  means={k:sum((probability(i,j) for i,j in pp),Fraction(0)) for k,pp in [('all_pairs',pairs),('adjacent',adjpairs)]};z=saved['scopes'][scope];assert z==load(O/view/(scope+'_results.json'))
  for k,m in means.items():assert z['expected'][k]==dict(numerator=m.numerator,denominator=m.denominator,value=float(m));meanchecks+=1
  movable={i for p in groups.values() if len({words[j] for j in p})>1 for i in p};mobility=dict(strata=len(groups),word_movable_strata=sum(len({words[j] for j in p})>1 for p in groups.values()),slots=len(rows),word_movable_slots=len(movable),lines=len(positions),lines_with_movable_slots=sum(any(i in movable for i in p) for p in positions),adjacent_slots_with_any_movable_endpoint=sum(i in movable or j in movable for i,j in adjpairs),movement_is_not_statistic_variance=True,all_original_slots_retained=True);assert mobility==z['mobility'];path=Path(z['allocation_path']);assert path==O/view/(scope+'_allocations.jsonl.gz') and sha(path)==z['allocation_sha256'];seed=int.from_bytes(hashlib.sha256(f'E188-fixed-pairs-v1|{digest}|{scope}'.encode()).digest()[:16],'big');rng=random.Random(seed);values={k:[] for k in means}
  with gzip.open(path,'rt',encoding='utf-8') as f:
   for n in range(999):
    rec=json.loads(next(f));ids=list(range(len(rows)))
    for p in groups.values():
     shuffled=p.copy();rng.shuffle(shuffled)
     for i,j in zip(p,shuffled):ids[i]=j
    assert rec['draw']==n and rec['donor_indices']==ids and sorted(ids)==list(range(len(rows)))
    for i,j in enumerate(ids):assert where[i]==where[j]
    expectedscore=score(ids);assert rec['scores']==expectedscore
    if scope=='line':assert expectedscore['all_pairs']==observed['all_pairs']
    for k in values:values[k].append(expectedscore[k])
    allocations+=1;scorechecks+=2
    if (n+1)%100==0:print(dict(view=view,scope=scope,draws=n+1,total_allocations=allocations,seconds=time.perf_counter()-start),flush=True)
   assert f.read()==''
  assert z['line_all_pair_invariant']==(True if scope=='line' else None)
  for k,m in means.items():
   if scope=='line' and k=='all_pairs':assert m==observed[k] and k not in z['contrasts'];continue
   tail=sum(abs(v*m.denominator-m.numerator)>=abs(observed[k]*m.denominator-m.numerator) for v in values[k]);out=dict(observed=observed[k],exact_mean=dict(numerator=m.numerator,denominator=m.denominator,value=float(m)),observed_minus_exact_mean=float(Fraction(observed[k])-m),permutations=999,extreme_draws=tail,two_sided_conditional_tail=(1+tail)/1000,minimum_null=min(values[k]),maximum_null=max(values[k]),MonteCarlo_mean=sum(values[k])/999);assert z['contrasts'][k]==out;family[digest+'|'+scope+'|'+k]=out['two_sided_conditional_tail']
assert len(cache)==4 and len(family)==12 and allocations==7992;adjusted={};running=0.
for i,key in enumerate(sorted(family,key=lambda key:(family[key],key))):running=max(running,family[key]*(12-i));adjusted[key]=min(1.,running)
tests={key:dict(raw_two_sided_tail=p,Holm_adjusted_tail=adjusted[key],family_adjusted_at_05=adjusted[key]<=.05) for key,p in family.items()};assert summary['tests']==tests
for key,value in dict(distinct_calculations=4,distinct_family_tests=12,permutations_per_scope=999,unique_allocations=7992,view_allocations=11988,adaptive_exploratory=True,no_directional_semantic_prediction=True,TRAIN_archive_only=True,held_out_text_parsed=False).items():assert summary[key]==value
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=18,views_verified=6,unique_calculations=4,donor_allocations_verified=allocations,integer_scores_verified=scorechecks,exact_rational_means_verified=meanchecks,Holm_family_tests_verified=12,prior_unique_hash_checks=len(prior),TRAIN_archive_only=True,adaptive_exploratory=True,seconds=time.perf_counter()-start));print(load(O/'validation.json'))
