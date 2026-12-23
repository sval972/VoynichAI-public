from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
from fractions import Fraction
import sys,json,gzip,math,itertools,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.statistics.page_allocation_controls import CountAllocationScorer,unique_binary_allocations
from src.statistics.prequential_cache import PrequentialLengthCache
O=Path('results/E181/v1');r=load('data/metadata/E181_preregistration.json');assert sha(r['protocol'])==r['sha256'] and not (O/'cases.json').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
cases=[]
for name,words in [('leaf_only',list('aaaaaabbbbbb')),('page_local',list('aaabbbaaabbb')),('balanced',list('abababababab')),('mixed_lengths',['a','cc','b','a','dd','b','a','cc','b','a','dd','b']),('single_page_groups',list('aaaaaabbbbbb'))]:
 slots=[dict(page='p'+str(i//3),folio_group='g'+str(i//3 if name=='single_page_groups' else i//6),fold=0,token=word,base_nll_bits=1.) for i,word in enumerate(words)];cases.append(dict(name=name,slots=slots))
dump(O/'cases.json',cases);started=time.perf_counter();allocation_count=normalization_count=0;results=[];maxloss=maxmass=0.
with (O/'allocation_ledger.jsonl.gz').open('xb') as raw, (O/'normalization_ledger.jsonl.gz').open('xb') as normraw:
 with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as file, gzip.GzipFile(fileobj=normraw,mode='wb',mtime=0) as normfile:
  for case in cases:
   slots=case['slots'];scorer=CountAllocationScorer(slots);observed=scorer.score();scopes=[]
   for scope in ('physical_group','development_fold'):
    n=tail=0
    for index in unique_binary_allocations(slots,scope):
     score=scorer.score(index,scope);selected=score['folio_weighted_bits']<=observed['folio_weighted_bits']+1e-12;tail+=selected;file.write((json.dumps(dict(case=case['name'],scope=scope,allocation=n,donor_indices=index,score=score,in_tail=selected),separators=(',',':'))+'\n').encode());n+=1;allocation_count+=1
    scopes.append(dict(scope=scope,allocations=n,tail_count=tail,exact_conditional_tail=tail/n))
   mass=Fraction(0);floating=[];sequences=0
   for words in itertools.product(*[('a','b') if len(z['token'])==1 else ('cc','dd') for z in slots]):
    rows=[{**z,'token':w} for z,w in zip(slots,words)];score=CountAllocationScorer(rows).score();caches={};bits=[];counts=Counter();sizes=Counter();prob=Fraction(1)
    for z in rows:
     cache=caches.setdefault(z['page'],PrequentialLengthCache());bits.append(cache.predict_and_observe(z['token'],1)['nll_bits']);key=(z['page'],z['token']);bucket=(z['page'],len(z['token']));prob*=Fraction(counts[key]+10,sizes[bucket]+20);counts[key]+=1;sizes[bucket]+=1
    countbits=math.fsum(score['page_nll_bits'].values());delta=abs(countbits-math.fsum(bits));maxloss=max(maxloss,delta);assert delta<=1e-10 and abs(countbits-(math.log2(prob.denominator)-math.log2(prob.numerator)))<=1e-10;normfile.write((json.dumps(dict(case=case['name'],sequence=sequences,tokens=list(words),count_nll_bits=countbits,sequential_nll_bits=math.fsum(bits),reference=[prob.numerator,prob.denominator]),separators=(',',':'))+'\n').encode());mass+=prob;floating.append(2**-countbits);sequences+=1;normalization_count+=1
   assert mass==1;approx=math.fsum(floating);maxmass=max(maxmass,abs(approx-1));assert abs(approx-1)<=1e-12;results.append(dict(case=case['name'],observed=observed,scopes=scopes,normalization_sequences=sequences,exact_mass=[mass.numerator,mass.denominator],approximate_mass=approx));file.flush();raw.flush();normfile.flush();normraw.flush();dump(O/'progress.json',dict(completed_cases=len(results),allocations=allocation_count,normalization_sequences=normalization_count,seconds=time.perf_counter()-started));print(dict(case=case['name'],scopes=scopes,seconds=time.perf_counter()-started),flush=True)
assert allocation_count==5062 and normalization_count==20480
def tail(case,scope):return next(s['exact_conditional_tail'] for c in results if c['case']==case for s in c['scopes'] if s['scope']==scope)
pred=dict(leaf_only_broad_small_within_group_one=tail('leaf_only','development_fold')<.05 and tail('leaf_only','physical_group')==1,page_local_within_group_small=tail('page_local','physical_group')<.05,balanced_within_group_one=tail('balanced','physical_group')==1,single_page_group_uninformative=tail('single_page_groups','physical_group')==1);dump(O/'case_results.json',results);dump(O/'summary.json',dict(predictions=pred,all_predictions_pass=all(pred.values()),allocations=allocation_count,normalization_sequences=normalization_count,maximum_count_sequential_difference=maxloss,maximum_total_probability_error=maxmass,manuscript_content_parsed=False,semantic_or_historical_claim=False));dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),CPU_only=True));print(load(O/'summary.json'))

