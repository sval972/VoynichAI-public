"""Independent E180 history reconstruction and page rising-factor audit."""
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict,Counter
import sys,csv,gzip,json,math,hashlib,random,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E180/v1');r=load('data/metadata/E180_preregistration.json');assert not (O/'validation.json').exists() and sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest','tests.test_prequential_cache','tests.test_archive_page_cache'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 24 tests' in q.stderr
folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');views=tuple(f'{w}_{p}' for w in ('ZL','IT') for p in ('strict-v1','uncertain-split-v1','uncertain-join-v1'));maximum=ordermax=countmax=0.;tokens=pages=resumed=stateschecked=0;summary=load(O/'summary.json');verified={};started=time.perf_counter()
def near(a,b,tol=1e-10):
 if isinstance(a,dict):assert set(a)==set(b);[near(a[k],b[k],tol) for k in a]
 elif isinstance(a,list):assert len(a)==len(b);[near(x,y,tol) for x,y in zip(a,b)]
 elif isinstance(a,float):assert math.isfinite(b) and abs(a-b)<=tol,(a,b)
 else:assert a==b,(a,b)
def cacheloss(bits,n,N):
 if N==0:return bits
 if n==0:return bits+math.log2((N+20)/20)
 return math.log2(N+20)-math.log2(n)-math.log1p((20/n)*2**(-bits))/math.log(2)
def state(seq):
 counts=Counter(z['token'] for z in seq);return dict(format='length-cache-v1',alpha=20.,counts=[dict(length=L,tokens=[[w,n] for w,n in sorted(counts.items()) if len(w)==L]) for L in sorted({len(w) for w in counts})])
def quantile(xs,p):
 a=sorted(xs);x=(len(a)-1)*p;i=int(x);return a[i]+(a[min(i+1,len(a)-1)]-a[i])*(x-i)
for view in views:
 source=Path('results/E006/v1')/view;target=O/view;records=[];bypage=defaultdict(list);base={};contracts={};keys=set();last=None;closed=set();pending=[]
 with gzip.open(source/'token_predictions.csv.gz','rt',encoding='utf-8',newline='') as file:
  for raw in csv.DictReader(file):
   assert raw['model']==('M1P','M2P','M1P_LEX','M2P_LEX')[len(pending)];pending.append(raw)
   if len(pending)<4:continue
   row=pending[1];fold=int(row['fold']);g=row['folio_group'];locus=row['locus_id'];page=locus.split('.')[0];word=row['token'];i=int(row['token_index']);L=int(row['length']);novel=bool(int(row['novel_to_fit']));d=json.loads(row['probability_components']);bits=float(row['nll_bits']);lex=float(pending[3]['nll_bits']);assert split[g]['split']=='train' and fold==folds[g] and page in split[g]['pages'] and L==len(word)
   for a in pending:
    for k in ('fold','folio_group','locus_id','token_index','token','length','novel_to_fit'):assert a[k]==row[k]
    assert json.loads(a['probability_components'])['missing_fitting_length']==d['missing_fitting_length']
   assert d['character_model']=='M2P' and d['lexical_weight']==0 and d['character_nll_bits']==bits;assert (locus,i) not in keys;keys.add((locus,i))
   if locus!=last:
    if last is not None:closed.add(last)
    assert locus not in closed and i==0
   else:assert i==records[-1]['token_index']+1
   last=locus;assert page not in contracts or contracts[page]==(g,fold);contracts[page]=(g,fold);assert (fold,word) not in base or base[fold,word]==bits;base[fold,word]=bits;z=dict(fold=fold,folio_group=g,locus_id=locus,page=page,token_index=i,token=word,length=L,base_nll_bits=bits,lex_nll_bits=lex,novel_to_fit=novel,missing_fitting_length=d['missing_fitting_length']);records.append(z);bypage[page].append(z);pending=[]
 assert not pending;expected=[];expectedstates=[]
 for page,items in bypage.items():
  losses=[];counts=Counter();lengthcounts=Counter();mid=len(items)//2
  for j,z in enumerate(items):
   n=counts[z['token']];N=lengthcounts[z['length']];loss=cacheloss(z['base_nll_bits'],n,N);expected.append({**z,'nll_bits':loss,'cache_nll_bits':loss,'prior_count':n,'bucket_total':N,'alpha':20.,'cache_weight':N/(N+20),'seen_earlier_on_page':n>0});losses.append(loss);counts[z['token']]+=1;lengthcounts[z['length']]+=1
  expectedstates.append(dict(page=page,fold=items[0]['fold'],folio_group=items[0]['folio_group'],tokens=len(items),midpoint=mid,midpoint_state=state(items[:mid]),final_state=state(items),resumed_predictions=len(items)-mid));resumed+=len(items)-mid;stateschecked+=2
  factors=[]
  for L,N in lengthcounts.items():factors.extend(math.log2(20+j) for j in range(N))
  for word,n in counts.items():
   bits=base[items[0]['fold'],word];factors.append(bits-math.log2(20));factors.extend(-math.log2(j)-math.log1p((20/j)*2**-bits)/math.log(2) for j in range(1,n))
  delta=abs(math.fsum(factors)-math.fsum(losses));countmax=max(countmax,delta);assert delta<=1e-10
  reverse=[];history=Counter();sizes=Counter()
  for z in reversed(items):reverse.append(cacheloss(z['base_nll_bits'],history[z['token']],sizes[z['length']]));history[z['token']]+=1;sizes[z['length']]+=1
  delta=abs(math.fsum(reverse)-math.fsum(losses));ordermax=max(ordermax,delta);assert delta<=1e-10
 with gzip.open(target/'token_predictions.jsonl.gz','rt',encoding='utf-8') as file:actual=[json.loads(line) for line in file]
 assert len(actual)==len(expected)
 for a,e in zip(actual,expected):maximum=max(maximum,abs(a['cache_nll_bits']-e['cache_nll_bits']));near(a,e)
 assert load(target/'page_states.json')==expectedstates;results=load(target/'results.json');KINDS={'M2P':'base_nll_bits','M2P_LEX':'lex_nll_bits','M2P_PAGECACHE':'cache_nll_bits'};aggregates={}
 for key in ('folio_group','page','fold'):
  buckets=defaultdict(list)
  for z in actual:buckets[z[key]].append(z)
  agg=[]
  for label,items in buckets.items():
   for model,k in KINDS.items():
    chars=sum(z['length'] for z in items);bits=math.fsum(z[k] for z in items);agg.append({key:label,'model':model,'tokens':len(items),'characters':chars,'nll_bits':bits,'bits_per_character':bits/chars})
  aggregates[key]=agg;near(results[{'folio_group':'folio_scores','page':'page_scores','fold':'fold_scores'}[key]],agg)
 scores={};reference=load(source/'results.json')
 for model,k in KINDS.items():
  selected=[z for z in aggregates['folio_group'] if z['model']==model];chars=sum(z['length'] for z in actual);scores[model]=dict(folio_groups=len(selected),pages=len(bypage),tokens=len(actual),characters=chars,folio_weighted_bits=math.fsum(z['bits_per_character'] for z in selected)/len(selected),character_weighted_bits=math.fsum(z[k] for z in actual)/chars)
  if model!='M2P_PAGECACHE':
   for key in reference['prediction'][model]:near(float(scores[model][key]),float(reference['prediction'][model][key]))
 near(results['scores'],scores);index={(z['model'],z['folio_group']):z for z in aggregates['folio_group']};groups=sorted(bypage_group for bypage_group in {z['folio_group'] for z in actual});contrasts=[];diff=[]
 for model in ('M2P','M2P_LEX'):
  values=[index[model,g]['bits_per_character']-index['M2P_PAGECACHE',g]['bits_per_character'] for g in groups];rng=random.Random(int.from_bytes(hashlib.sha256(f"E180-bootstrap-v1|{reference['view_fingerprint']}|{model}|M2P_PAGECACHE".encode()).digest()[:16],'big'));draws=[math.fsum(rng.choice(values) for _ in groups)/len(groups) for i in range(2000)];contrasts.append(dict(baseline=model,candidate='M2P_PAGECACHE',mean_folio_improvement_bits=math.fsum(values)/len(values),fixed_score_folio_resampling_2_5_97_5=[quantile(draws,.025),quantile(draws,.975)],replicates=2000,folio_groups=len(groups)));diff.extend(dict(baseline=model,folio_group=g,improvement_bits=d) for g,d in zip(groups,values))
 near(results['contrasts'],contrasts);near(results['folio_differences'],diff);sub=[];buckets=defaultdict(list)
 for z in actual:buckets[(z['seen_earlier_on_page'],z['novel_to_fit'],z['missing_fitting_length'])].append(z)
 for (seen,novel,missing),items in sorted(buckets.items()):
  for model,k in KINDS.items():
   chars=sum(z['length'] for z in items);bits=math.fsum(z[k] for z in items);sub.append(dict(seen_earlier_on_page=seen,novel_to_fit=novel,missing_fitting_length=missing,model=model,tokens=len(items),characters=chars,nll_bits=bits,bits_per_character=bits/chars))
 near(results['subgroup_scores'],sub);verified[view]=dict(scores=scores,contrasts=contrasts,view_fingerprint=reference['view_fingerprint']);near(summary['views'][view],verified[view]);tokens+=len(actual);pages+=len(bypage);print(dict(view_verified=view,tokens=len(actual),pages=len(bypage),seconds=time.perf_counter()-started),flush=True)
assert summary['all_views_improve_M2P']==all(z['scores']['M2P_PAGECACHE']['folio_weighted_bits']<z['scores']['M2P']['folio_weighted_bits'] for z in verified.values()) and summary['all_views_improve_global_LEX']==all(z['scores']['M2P_PAGECACHE']['folio_weighted_bits']<z['scores']['M2P_LEX']['folio_weighted_bits'] for z in verified.values()) and summary['training_archive_only'] and not summary['held_out_text_parsed'] and not summary['global_base_fitted'] and summary['alpha']==20 and not summary['word_order_or_semantic_claim'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=24,views_verified=6,token_predictions_verified=tokens,pages_verified=pages,serialized_states_verified=stateschecked,resumed_predictions_verified=resumed,bootstrap_draws_verified=24000,maximum_token_loss_difference=maximum,maximum_count_product_difference=countmax,maximum_reverse_order_difference=ordermax,prior_unique_hash_checks=len(prior),TRAIN_archive_only=True,held_out_text_parsed=False));print(load(O/'validation.json'))
