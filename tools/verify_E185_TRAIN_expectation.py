"""Independent exact-rational E185 native mean audit; no production mean/scorer."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
from fractions import Fraction
import sys,json,gzip,math,hashlib,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from src.statistics.hypergeometric_recurrence_reference import recurrence_weights
O=Path('results/E185/v1');r=load('data/metadata/E185_preregistration.json');assert not (O/'validation.json').exists() and sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest','tests.test_hypergeometric_recurrence_reference','tests.test_allocation_expectation','tests.test_page_allocation_controls','tests.test_prequential_cache'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 40 tests' in q.stderr
folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');old=load('results/E182/v1/summary.json');summary=load(O/'summary.json');views=tuple(f'{w}_{p}' for w in ('ZL','IT') for p in ('strict-v1','uncertain-split-v1','uncertain-join-v1'));scopes=('physical_group','development_fold');references={};pmfs={};unique_terms=view_terms=0;maximum=0.;started=time.perf_counter()
def near(a,b):
 global maximum
 if isinstance(a,dict):assert set(a)==set(b);[near(a[k],b[k]) for k in a]
 elif isinstance(a,list):assert len(a)==len(b);[near(x,y) for x,y in zip(a,b)]
 elif isinstance(a,float):assert math.isfinite(b);d=abs(a-b);maximum=max(maximum,d);assert d<=1e-10,(a,b,d)
 else:assert a==b,(a,b)
for view in views:
 with gzip.open(Path('results/E180/v1')/view/'token_predictions.jsonl.gz','rt',encoding='utf-8') as f:rows=[json.loads(line) for line in f]
 slots=[];pages={};chars=Counter();sizes=Counter();bases={};counts=Counter()
 for z in rows:
  p=z['page'];g=z['folio_group'];fold=z['fold'];w=z['token'];L=z['length'];b=z['base_nll_bits'];assert L==len(w) and split[g]['split']=='train' and fold==folds[g] and p in split[g]['pages'];assert p not in pages or pages[p]==(g,fold);assert (fold,w) not in bases or bases[fold,w]==b;pages[p]=(g,fold);bases[fold,w]=b;chars[p]+=L;sizes[p,L]+=1;counts[fold,w]+=1;slots.append(dict(page=p,folio_group=g,fold=fold,token=w,base_nll_bits=float(b)))
 digest=hashlib.sha256(json.dumps(slots,ensure_ascii=False,separators=(',',':')).encode('utf-8')).hexdigest();fingerprint=old['views'][view]['view_fingerprint'];actual=load(O/view/'results.json');near(summary['views'][view],actual);assert actual['slot_sha256']==digest and actual['view_fingerprint']==fingerprint and actual['slot_count']==len(slots) and actual['characters']==sum(chars.values())
 if fingerprint in references:
  canonical,priorhash,expectedscopes=references[fingerprint];assert digest==priorhash and actual['calculation_alias']==canonical
 else:
  assert actual['calculation_alias'] is None;expectedscopes={};factors={}
  for key,K in counts.items():
   b=bases[key];terms=[b-math.log2(20)]+[-math.log2(j)-math.log1p(20*2**-b/j)/math.log(2) for j in range(1,K)];factors[key]=[0.]+[math.fsum(reversed(terms[:m])) for m in range(1,K+1)]
  for scope in scopes:
   buckets=defaultdict(list)
   for z in slots:buckets[z['folio_group'] if scope=='physical_group' else z['fold'],len(z['token'])].append(z)
   z=actual['scopes'][scope];assert sha(z['marginal_path'])==z['marginal_sha256'];parts=defaultdict(list)
   for (p,L),n in sizes.items():parts[p].append(math.fsum(math.log2(20+j) for j in range(n)))
   nterms=0
   with gzip.open(z['marginal_path'],'rt',encoding='utf-8') as f:
    for stratum,items in buckets.items():
     N=len(items);words=Counter(x['token'] for x in items);pagecounts=Counter(x['page'] for x in items);fold=items[0]['fold']
     for w,K in words.items():
      for p,n in pagecounts.items():
       line=f.readline();assert line;term=json.loads(line);key=N,K,n
       if key not in pmfs:pmfs[key]=recurrence_weights(N,K,n)
       weights=pmfs[key];mass=sum((prob for m,prob in weights),Fraction(0));mean=sum((m*prob for m,prob in weights),Fraction(0));assert mass==1 and mean==Fraction(n*K,N);value=math.fsum(reversed([float(prob)*factors[fold,w][m] for m,prob in weights]));expected=dict(marginal=nterms,page=p,word=w,stratum=list(stratum),N=N,K=K,n=n,expected_count_factor_nll_bits=value,hypergeometric_mean_count=float(mean));near(term,expected);parts[p].append(value);nterms+=1
    assert not f.readline()
   assert nterms==z['marginal_terms'];unique_terms+=nterms;pagebits={p:math.fsum(reversed(parts[p])) for p in pages};leafchars=Counter();leafparts=defaultdict(list)
   for p,b in pagebits.items():g=pages[p][0];leafchars[g]+=chars[p];leafparts[g].append(b)
   leaves={g:math.fsum(bits)/leafchars[g] for g,bits in leafparts.items()};expected=dict(page_nll_bits=pagebits,folio_bits_per_character=leaves,folio_weighted_bits=math.fsum(leaves.values())/len(leaves),character_weighted_bits=math.fsum(pagebits.values())/sum(chars.values()),total_nll_bits=math.fsum(pagebits.values()),scope=scope,mean_only_not_variance_or_tail=True);near(z['expected'],expected);expectedscopes[scope]=dict(expected=z['expected'],marginal_terms=nterms,marginal_path=z['marginal_path'],marginal_sha256=z['marginal_sha256']);print(dict(view=view,scope=scope,marginals_verified=unique_terms,unique_pmf_distributions=len(pmfs),seconds=time.perf_counter()-started),flush=True)
  references[fingerprint]=(view,digest,expectedscopes)
 for scope in scopes:
  z=actual['scopes'][scope];observed=old['views'][view]['observed_total_nll_bits'];mc=old['views'][view]['scopes'][scope]['mean_null_total_nll_bits'];expected=expectedscopes[scope]['expected']['total_nll_bits'];near(z,{**expectedscopes[scope],'observed_total_nll_bits':observed,'analytical_mean_minus_observed_bits':expected-observed,'analytical_mean_minus_observed_bits_per_character':(expected-observed)/sum(chars.values()),'E182_MonteCarlo_mean_total_nll_bits':mc,'analytical_minus_MonteCarlo_mean_bits':expected-mc,'unchanged_E182_conditional_tail':old['views'][view]['scopes'][scope]['conditional_tail'],'adaptive_prediction_pass':expected>observed});view_terms+=z['marginal_terms']
pred={scope:all(summary['views'][v]['scopes'][scope]['adaptive_prediction_pass'] for v in views) for scope in scopes};assert summary['predictions']==pred and summary['all_predictions_pass']==all(pred.values()) and summary['distinct_calculations']==len(references)==4 and summary['unique_marginal_terms']==unique_terms==395956 and summary['view_marginal_terms']==view_terms==658964 and summary['adaptive_not_independent_confirmation'] and summary['TRAIN_archive_only'] and not summary['held_out_text_parsed'] and not summary['original_E182_tails_or_draws_changed'] and summary['mean_only_not_variance_or_tail'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=40,views_verified=6,unique_calculations=4,unique_marginals_independently_verified=unique_terms,view_marginals=view_terms,exact_recurrence_distributions_verified=len(pmfs),maximum_independent_difference=maximum,prior_unique_hash_checks=len(prior),adaptive_not_independent_confirmation=True,TRAIN_archive_only=True,mean_only_not_variance_or_tail=True));print(load(O/'validation.json'))
