from pathlib import Path
import sys,time,unittest,json
from fractions import Fraction
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E276_control_spec import CORPORA
from src.statistics.ranked_page_similarity import squared_cosine,pair_profile,fingerprint,encode,all_orders
begin=time.perf_counter();O=Path('results/E276/v1');reg=load('data/metadata/E276_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'summary.json').exists()
suite=unittest.defaultTestLoader.discover('tests',pattern='test_ranked_page_similarity.py');result=unittest.TextTestRunner().run(suite);assert result.wasSuccessful();dump(O/'fixtures.json',dict(status='pass',fixtures=result.testsRun))
summaries={};full=[];pairs=[]
def F(d):return Fraction(d['numerator'],d['denominator'])
for name,s in CORPORA.items():
    v=s['vectors'];rows=all_orders(v,s['topics']);by={tuple(r['order']):r for r in rows}
    for i in range(6):
        for j in range(i+1,6):pairs.append(dict(corpus=name,pages=[i,j],squared_cosine=encode(squared_cosine(v[i],v[j]))))
    scores=[F(r['adjacent_squared_cosine_sum']) for r in rows];lo,hi=min(scores),max(scores)
    maxima=[r['order'] for r in rows if F(r['adjacent_squared_cosine_sum'])==hi]
    assert all(F(r['adjacent_squared_cosine_sum'])==F(by[tuple(reversed(r['order']))]['adjacent_squared_cosine_sum']) for r in rows)
    sums=dict(permutations=len(rows),profile=fingerprint(pair_profile(v)),profile_values=[encode(q) for q in pair_profile(v)],unique_profiles=len(set(r['profile_sha256'] for r in rows)),min_adjacent_sum=encode(lo),max_adjacent_sum=encode(hi),range_adjacent_sum=encode(hi-lo),maximizing_orders=maxima,minimum_orders=[r['order'] for r in rows if F(r['adjacent_squared_cosine_sum'])==lo],reference=by[tuple(s['reference_order'])],reversals_equal=True,optimizer_direction_ambiguous=len(maxima)>=2 and all(list(reversed(p)) in maxima for p in maxima))
    if 'alternating_order' in s:sums['alternating']=by[tuple(s['alternating_order'])]
    summaries[name]=sums;full +=[dict(corpus=name,**r) for r in rows]
savegz(O/'order_records.jsonl.gz',full);dump(O/'pair_values.json',pairs)
pred=dict(all1440_rank_profiles_invariant=all(s['unique_profiles']==1 and s['permutations']==720 for s in summaries.values()),both_order_sensitive_ranges_positive=all(F(s['range_adjacent_sum'])>0 for s in summaries.values()),all1440_reversals_equal=all(s['reversals_equal'] for s in summaries.values()),one_vs_five_topic_switches_same_profile=summaries['TWO_TOPIC']['reference']['topic_switches']==1 and summaries['TWO_TOPIC']['alternating']['topic_switches']==5 and summaries['TWO_TOPIC']['reference']['profile_sha256']==summaries['TWO_TOPIC']['alternating']['profile_sha256'],both_optimizer_directions_unidentified=all(s['optimizer_direction_ambiguous'] for s in summaries.values()))
dump(O/'summary.json',dict(corpora=summaries,predictions=pred,joint_control_pass=all(pred.values()),not_unread_paper_estimator_replication=True,no_native_or_historical_chronology_or_semantics_claim=True))
dump(O/'execution.json',dict(status='complete',seconds=time.perf_counter()-begin,order_records=len(full),pair_records=len(pairs),fixtures=result.testsRun))
print(dict(status='complete',orders=len(full),predictions=pred))
