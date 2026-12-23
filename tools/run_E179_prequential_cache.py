from pathlib import Path
from datetime import datetime,timezone
import sys,itertools,math,gzip,json,time
from fractions import Fraction
from collections import Counter
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.statistics.prequential_cache import PrequentialLengthCache
O=Path('results/E179/v1');r=load('data/metadata/E179_preregistration.json');assert not (O/'sequence_ledger.jsonl.gz').exists();assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
started=time.perf_counter();conditions=[];summaries=[];maxloss=maxprefix=maxmass=maxorder=0.;sequences=0;resumechecks=0;groups={}
def condition(words,probabilities,template):
 return dict(condition=len(conditions),words=words,probabilities={w:[p.numerator,p.denominator] for w,p in probabilities.items()},external_length_template=template)
for words,probabilities in ((['a','b'],[Fraction(1,2),Fraction(1,2)]),(['a','b','c'],[Fraction(1,8),Fraction(1,4),Fraction(5,8)]),(['a','b','c','d'],[Fraction(1,10),Fraction(2,10),Fraction(3,10),Fraction(4,10)])):
 for N in range(7):conditions.append(condition(words,dict(zip(words,probabilities)),[1]*N))
words=['a','b','cc','dd'];probabilities=dict(zip(words,(Fraction(1,4),Fraction(3,4),Fraction(2,5),Fraction(3,5))))
for template in itertools.product((1,2),repeat=6):conditions.append(condition(words,probabilities,list(template)))
assert len(conditions)==85;dump(O/'conditions.json',conditions)
with (O/'sequence_ledger.jsonl.gz').open('xb') as raw:
 with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as compressed:
  for c in conditions:
   q={w:Fraction(*p) for w,p in c['probabilities'].items()};choices=[[w for w in c['words'] if len(w)==L] for L in c['external_length_template']];mass=Fraction(0);approx=[];Nseq=0
   for sequence in itertools.product(*choices):
    cache=PrequentialLengthCache(20);mid=len(sequence)//2;other=PrequentialLengthCache.from_snapshot(cache.snapshot()) if mid==0 else None;midpoint_state=cache.snapshot() if mid==0 else None;resumed_scores=[];score_rows=[];prefix_norms=[];exact=Fraction(1);counts=Counter();bucket=Counter();bits=0.
    for i,w in enumerate(sequence):
     L=len(w);normalization=sum(2**-cache.score(word,-math.log2(float(q[word])))['nll_bits'] for word in c['words'] if len(word)==L);prefix_norms.append(normalization);maxprefix=max(maxprefix,abs(normalization-1));assert abs(normalization-1)<=1e-12;value=cache.predict_and_observe(w,-math.log2(float(q[w])));score_rows.append(value);bits+=value['nll_bits'];exact*=Fraction(counts[w]+20*q[w],bucket[L]+20);counts[w]+=1;bucket[L]+=1
     if other is not None:resumed=other.predict_and_observe(w,-math.log2(float(q[w])));assert resumed==value;resumed_scores.append(resumed);resumechecks+=1
     if i+1==mid:midpoint_state=cache.snapshot();other=PrequentialLengthCache.from_snapshot(json.loads(json.dumps(midpoint_state)))
    assert other is not None and other.snapshot()==cache.snapshot();reference=math.log2(exact.denominator)-math.log2(exact.numerator);delta=abs(bits-reference);maxloss=max(maxloss,delta);assert delta<=1e-10;key=(tuple((w,p.numerator,p.denominator) for w,p in sorted(q.items())),tuple(sorted(counts.items())));
    if key in groups:maxorder=max(maxorder,abs(groups[key]-bits));assert abs(groups[key]-bits)<=1e-10
    else:groups[key]=bits
    row=dict(sequence_index=sequences,condition=c['condition'],tokens=list(sequence),external_length_template=c['external_length_template'],preupdate_scores=score_rows,prefix_normalization=prefix_norms,total_nll_bits=bits,reference_numerator=exact.numerator,reference_denominator=exact.denominator,rational_reference_nll_bits=reference,final_state=cache.snapshot(),midpoint_resume_exact=True,midpoint_state=midpoint_state,resumed_preupdate_scores=resumed_scores);compressed.write((json.dumps(row,separators=(',',':'))+'\n').encode('utf-8'));mass+=exact;approx.append(2**-bits);Nseq+=1;sequences+=1
   assert mass==1;approxmass=math.fsum(approx);maxmass=max(maxmass,abs(approxmass-1));assert abs(approxmass-1)<=1e-12;summaries.append(dict(condition=c['condition'],sequences=Nseq,exact_total_numerator=mass.numerator,exact_total_denominator=mass.denominator,approximate_total_probability=approxmass));compressed.flush();raw.flush();dump(O/'progress.json',dict(conditions=len(summaries),total_conditions=85,sequences=sequences,seconds=time.perf_counter()-started))
   if len(summaries)%10==0:print(dict(conditions=len(summaries),sequences=sequences,seconds=time.perf_counter()-started),flush=True)
assert sequences==10777;dump(O/'normalization_conditions.json',summaries);cache=PrequentialLengthCache();rare=[cache.predict_and_observe('a',9000) for i in range(2)];q=Fraction(1,2**9000);exact=q*(1+20*q)/21;reference=math.log2(exact.denominator)-math.log2(exact.numerator);assert abs(sum(z['nll_bits'] for z in rare)-reference)<=1e-10;one=PrequentialLengthCache();onepoint=[one.predict_and_observe('a',0) for i in range(20)];assert all(abs(z['nll_bits'])<=1e-12 for z in onepoint);dump(O/'extreme_controls.json',dict(rare_base_bits=9000,rare_two_scores=rare,rare_exact_reference_nll_bits=reference,one_point_scores=onepoint,large_integer_fraction_not_serialized=True));dump(O/'summary.json',dict(conditions=85,sequences=10777,prefix_normalization_pass=True,exact_rational_normalization_pass=True,serialized_midpoint_continuation_pass=True,order_invariance_pass=True,maximum_loss_difference=maxloss,maximum_prefix_normalization_error=maxprefix,maximum_total_probability_error=maxmass,maximum_same_count_order_difference=maxorder,resumed_token_predictions_checked=resumechecks,numerical_prediction_pass=True,manuscript_content_parsed=False,semantic_or_order_evidence=False));dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(load(O/'summary.json'))
