from pathlib import Path
from datetime import datetime,timezone
import sys,itertools,math,gzip,json,subprocess,time
from fractions import Fraction
from collections import Counter
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E179/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E179_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest','tests.test_prequential_cache'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 13 tests' in q.stderr
expected=[]
for words,p in ((['a','b'],[Fraction(1,2),Fraction(1,2)]),(['a','b','c'],[Fraction(1,8),Fraction(1,4),Fraction(5,8)]),(['a','b','c','d'],[Fraction(1,10),Fraction(2,10),Fraction(3,10),Fraction(4,10)])):
 for N in range(7):expected.append(dict(condition=len(expected),words=words,probabilities={w:[v.numerator,v.denominator] for w,v in zip(words,p)},external_length_template=[1]*N))
words=['a','b','cc','dd'];p=(Fraction(1,4),Fraction(3,4),Fraction(2,5),Fraction(3,5))
for template in itertools.product((1,2),repeat=6):expected.append(dict(condition=len(expected),words=words,probabilities={w:[v.numerator,v.denominator] for w,v in zip(words,p)},external_length_template=list(template)))
assert load(O/'conditions.json')==expected;norm=load(O/'normalization_conditions.json');assert len(norm)==85;maxloss=maxprefix=maxmass=maxorder=0.;seqcount=resumed=0;groups={};started=time.perf_counter()
def nll(prob):return math.log2(prob.denominator)-math.log2(prob.numerator)
def state(tokens):
 counts=Counter(tokens);return dict(format='length-cache-v1',alpha=20.,counts=[dict(length=L,tokens=[[w,n] for w,n in sorted(counts.items()) if len(w)==L]) for L in sorted(set(len(w) for w in tokens))])
with gzip.open(O/'sequence_ledger.jsonl.gz','rt',encoding='utf-8') as file:
 for c,summary in zip(expected,norm):
  probabilities={w:Fraction(*v) for w,v in c['probabilities'].items()};choices=[[w for w in c['words'] if len(w)==L] for L in c['external_length_template']];mass=Fraction(0);approx=[];condition_count=0
  for sequence in itertools.product(*choices):
   row=json.loads(next(file));assert row['sequence_index']==seqcount and row['condition']==c['condition'] and row['tokens']==list(sequence) and row['external_length_template']==c['external_length_template'] and row['midpoint_resume_exact'];N=len(sequence);mid=N//2;assert row['midpoint_state']==state(sequence[:mid]) and row['final_state']==state(sequence) and len(row['preupdate_scores'])==len(row['prefix_normalization'])==N and row['resumed_preupdate_scores']==row['preupdate_scores'][mid:];resumed+=N-mid
   counts=Counter(sequence);lengthcounts=Counter(len(w) for w in sequence);reference=Fraction(1)
   for w,count in counts.items():
    for j in range(count):reference*=20*probabilities[w]+j
   for L,count in lengthcounts.items():
    for j in range(count):reference/=20+j
   assert row['reference_numerator']==reference.numerator and row['reference_denominator']==reference.denominator;bits=0.
   for i,w in enumerate(sequence):
    prior=list(sequence[:i]);n=prior.count(w);total=sum(len(t)==len(w) for t in prior);value=Fraction(n+20*probabilities[w],total+20);z=row['preupdate_scores'][i];assert z['prior_count']==n and z['bucket_total']==total and z['alpha']==20. and z['cache_weight']==total/(total+20) and z['base_nll_bits']==-math.log2(float(probabilities[w]));delta=abs(z['nll_bits']-nll(value));maxloss=max(maxloss,delta);assert delta<=1e-10;bits+=z['nll_bits'];prefix=sum(Fraction(prior.count(t)+20*probabilities[t],total+20) for t in c['words'] if len(t)==len(w));assert prefix==1;error=abs(row['prefix_normalization'][i]-1);maxprefix=max(maxprefix,error);assert error<=1e-12
   assert bits==row['total_nll_bits'];reference_bits=nll(reference);delta=abs(bits-reference_bits);maxloss=max(maxloss,delta);assert row['rational_reference_nll_bits']==reference_bits and delta<=1e-10;key=(tuple((w,v.numerator,v.denominator) for w,v in sorted(probabilities.items())),tuple(sorted(counts.items())))
   if key in groups:maxorder=max(maxorder,abs(bits-groups[key]));assert abs(bits-groups[key])<=1e-10
   else:groups[key]=bits
   mass+=reference;approx.append(2**-bits);seqcount+=1;condition_count+=1
  assert mass==1;approxmass=math.fsum(approx);assert summary==dict(condition=c['condition'],sequences=condition_count,exact_total_numerator=1,exact_total_denominator=1,approximate_total_probability=approxmass);maxmass=max(maxmass,abs(approxmass-1));assert abs(approxmass-1)<=1e-12
  if (c['condition']+1)%10==0:print(dict(conditions_verified=c['condition']+1,sequences=seqcount,seconds=time.perf_counter()-started),flush=True)
 assert not file.readline()
assert seqcount==10777;extreme=load(O/'extreme_controls.json');rare=Fraction(1,2**9000);reference=nll(rare*(1+20*rare)/21);assert extreme['rare_base_bits']==9000 and extreme['rare_exact_reference_nll_bits']==reference and abs(sum(z['nll_bits'] for z in extreme['rare_two_scores'])-reference)<=1e-10 and len(extreme['one_point_scores'])==20 and all(abs(z['nll_bits'])<=1e-12 for z in extreme['one_point_scores']);s=load(O/'summary.json');assert s['conditions']==85 and s['sequences']==10777 and s['resumed_token_predictions_checked']==resumed and all(s[k] for k in ('prefix_normalization_pass','exact_rational_normalization_pass','serialized_midpoint_continuation_pass','order_invariance_pass','numerical_prediction_pass')) and not s['manuscript_content_parsed'] and not s['semantic_or_order_evidence'];assert abs(s['maximum_loss_difference']-maxloss)<=1e-10 and s['maximum_prefix_normalization_error']==maxprefix and s['maximum_total_probability_error']==maxmass and s['maximum_same_count_order_difference']==maxorder;prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=13,conditions_verified=85,sequences_verified=10777,prefixes_verified=sum(len(template['external_length_template'])*z['sequences'] for template,z in zip(expected,norm)),exact_rational_normalizations=85,serialized_states_verified=21554,resumed_predictions_verified=resumed,maximum_log_loss_difference=maxloss,maximum_prefix_normalization_error=maxprefix,maximum_total_probability_error=maxmass,maximum_same_count_order_difference=maxorder,extreme_controls_verified=22,prior_unique_hash_checks=len(prior),manuscript_content_parsed=False));print(load(O/'validation.json'))
