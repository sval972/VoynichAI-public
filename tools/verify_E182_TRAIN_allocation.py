"""Independent E182 donor/score reconstruction; no production scorer imported."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
import sys,json,gzip,math,time,random,hashlib,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E182/v1');r=load('data/metadata/E182_preregistration.json');assert not (O/'validation.json').exists() and sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest','tests.test_prequential_cache','tests.test_page_allocation_controls','tests.test_archive_page_cache','tests.test_E182_allocation_integration'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 43 tests' in q.stderr
folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');E180=load('results/E180/v1/summary.json');summary=load(O/'summary.json');started=time.perf_counter();maxscore=maxbase=0.;allocations=0;preds={};views=tuple(f'{w}_{p}' for w in ('ZL','IT') for p in ('strict-v1','uncertain-split-v1','uncertain-join-v1'));scopes=('physical_group','development_fold')
def near(a,b):
 global maxscore
 if isinstance(a,dict):assert set(a)==set(b);[near(a[k],b[k]) for k in a]
 elif isinstance(a,list):assert len(a)==len(b);[near(x,y) for x,y in zip(a,b)]
 elif isinstance(a,float):assert math.isfinite(b);d=abs(a-b);maxscore=max(maxscore,d);assert d<=1e-10,(a,b,d)
 else:assert a==b,(a,b)
for view in views:
 target=O/view
 with gzip.open(Path('results/E180/v1')/view/'token_predictions.jsonl.gz','rt',encoding='utf-8') as f:rows=[json.loads(line) for line in f]
 reference=load(Path('results/E180/v1')/view/'results.json');pages={};groups={};bases={};sizes=Counter();characters=Counter();wordtotals=Counter()
 for z in rows:
  g=z['folio_group'];p=z['page'];fold=z['fold'];w=z['token'];L=z['length'];b=z['base_nll_bits'];assert L==len(w) and split[g]['split']=='train' and fold==folds[g] and p in split[g]['pages'];assert p not in pages or pages[p]==(g,fold);assert g not in groups or groups[g]==fold;assert (fold,w) not in bases or bases[fold,w]==b;pages[p]=(g,fold);groups[g]=fold;bases[fold,w]=b;sizes[p,L]+=1;characters[p]+=L;wordtotals[fold,w]+=1
 denominator={p:math.fsum(math.log2(20+j) for (page,L),N in sizes.items() if page==p for j in range(N)) for p in pages};factors={}
 for key,N in wordtotals.items():
  b=bases[key];terms=[b-math.log2(20)]+[-math.log2(j)-math.log1p(20/j*2**-b)/math.log(2) for j in range(1,N)];factors[key]=[0.]+[math.fsum(terms[:n]) for n in range(1,N+1)]
 def calculate(index):
  counts=Counter((rows[i]['page'],rows[j]['token']) for i,j in enumerate(index));loss={p:math.fsum([denominator[p]]+[factors[pages[p][1],word][N] for (page,word),N in counts.items() if page==p]) for p in pages};leafchars={g:sum(characters[p] for p in pages if pages[p][0]==g) for g in groups};leaf={g:math.fsum(loss[p] for p in pages if pages[p][0]==g)/leafchars[g] for g in groups};return dict(page_nll_bits=loss,folio_bits_per_character=leaf,folio_weighted_bits=math.fsum(leaf.values())/len(leaf),character_weighted_bits=math.fsum(loss.values())/sum(characters.values()))
 observed=calculate(list(range(len(rows))));observed_total=math.fsum(observed['page_nll_bits'].values());actual=load(target/'results.json');near(actual['observed'],observed);near(actual['observed_total_nll_bits'],observed_total);baseline=math.fsum(z['base_nll_bits'] for z in rows);near(actual['baseline_total_nll_bits'],baseline)
 for p,loss in observed['page_nll_bits'].items():near(loss,next(z['nll_bits'] for z in reference['page_scores'] if z['page']==p and z['model']=='M2P_PAGECACHE'))
 for key in ('folio_weighted_bits','character_weighted_bits'):near(observed[key],reference['scores']['M2P_PAGECACHE'][key])
 fingerprint=E180['views'][view]['view_fingerprint'];assert actual['view_fingerprint']==fingerprint and actual['slots']==len(rows) and actual['characters']==sum(characters.values());results={}
 for scope in scopes:
  buckets=defaultdict(list)
  for i,z in enumerate(rows):buckets[z['folio_group'] if scope=='physical_group' else z['fold'],len(z['token'])].append(i)
  rng=random.Random(int.from_bytes(hashlib.sha256(f'E182-allocation-v1|{fingerprint}|{scope}'.encode()).digest()[:16],'big'));values=[]
  with gzip.open(target/(scope+'.jsonl.gz'),'rt',encoding='utf-8') as f:
   for n,line in enumerate(f):
    z=json.loads(line);index=z['donor_indices'];expected=list(range(len(rows)))
    for bucket in buckets.values():
     donors=list(bucket);rng.shuffle(donors)
     for i,j in zip(bucket,donors):expected[i]=j
    assert z['permutation']==n and index==expected and sorted(index)==list(range(len(rows)))
    for i,j in enumerate(index):assert len(rows[i]['token'])==len(rows[j]['token']) and rows[i]['fold']==rows[j]['fold'] and (scope!='physical_group' or rows[i]['folio_group']==rows[j]['folio_group'])
    score=calculate(index);near(z['score'],score);total=math.fsum(score['page_nll_bits'].values());near(z['total_nll_bits'],total);base=math.fsum(rows[j]['base_nll_bits'] for j in index);delta=abs(base-baseline);maxbase=max(maxbase,delta);assert delta<=1e-10;near(z['baseline_nll_bits'],base)
    if scope=='physical_group':
     for g in groups:assert abs(math.fsum(rows[j]['base_nll_bits'] for i,j in enumerate(index) if rows[i]['folio_group']==g)-math.fsum(z['base_nll_bits'] for z in rows if z['folio_group']==g))<=1e-10
    values.append(z['total_nll_bits']);allocations+=1
  assert len(values)==199;tail=sum(x<=actual['observed_total_nll_bits']+1e-12 for x in values);prob=(1+tail)/200;eligible=[b for b in buckets.values() if len({rows[i]['page'] for i in b})>=2 and len({rows[i]['token'] for i in b})>=2];movable={i for b in eligible for i in b};leafpages=defaultdict(set)
  for z in rows:leafpages[z['folio_group']].add(z['page'])
  result=dict(permutations=199,tail_count=tail,conditional_tail=prob,observed_total_nll_bits=actual['observed_total_nll_bits'],mean_null_total_nll_bits=math.fsum(values)/199,mean_null_minus_observed_bits=math.fsum(values)/199-actual['observed_total_nll_bits'],minimum_null_total_nll_bits=min(values),maximum_null_total_nll_bits=max(values),small_tail_prediction_pass=prob<=.05,strata=len(buckets),movable_strata=len(eligible),slots=len(rows),movable_slots=len(movable),physical_groups=len(groups),physical_groups_with_movable_slots=len({rows[i]['folio_group'] for i in movable}),pages=len(pages),pages_with_movable_slots=len({rows[i]['page'] for i in movable}),single_page_physical_groups=sum(len(p)==1 for p in leafpages.values()),all_original_slots_retained=True,observed_pooled_bits_per_character=actual['observed']['character_weighted_bits'],mean_null_pooled_bits_per_character=math.fsum(values)/199/sum(characters.values()));near(actual['scopes'][scope],result);results[scope]=result
  print(dict(view=view,scope=scope,allocations_verified=allocations,seconds=time.perf_counter()-started),flush=True)
 near(summary['views'][view],actual);preds[view]=results
expectedpred={scope:all(preds[v][scope]['small_tail_prediction_pass'] for v in views) for scope in scopes};assert summary['predictions']==expectedpred and summary['all_predictions_pass']==all(expectedpred.values()) and allocations==summary['allocations']==2388 and summary['distinct_fingerprints']==len({E180['views'][v]['view_fingerprint'] for v in views})==4 and summary['TRAIN_archive_only'] and not summary['held_out_text_parsed'] and not summary['global_base_or_alpha_fitted'] and not summary['semantic_or_historical_claim'];near(summary['maximum_fixed_base_total_difference'],maxbase);prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=43,views_verified=6,distinct_fingerprints=4,allocations_independently_verified=2388,maximum_score_difference=maxscore,maximum_base_invariance_difference=maxbase,prior_unique_hash_checks=len(prior),TRAIN_archive_only=True,held_out_text_parsed=False,model_fitting=False));print(load(O/'validation.json'))
