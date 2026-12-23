"""Independent exact pair/order reconstruction; imports no production similarity kernel."""
from pathlib import Path
import json,gzip,hashlib,itertools,time,sys,unittest
from fractions import Fraction
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import prior_checks
T=time.perf_counter();R=Path.cwd();O=R/'results/E276/v1'
def j(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def h(p):
    with (R/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def D(q):return dict(numerator=q.numerator,denominator=q.denominator)
def Q(d):return Fraction(d['numerator'],d['denominator'])
def score(a,b):
    aa=sum(x**2 for x in a);bb=sum(y**2 for y in b);ab=sum(a[i]*b[i] for i in range(len(a)))
    return Fraction(ab**2,aa*bb)
def fp(values):return hashlib.sha256(json.dumps([D(q) for q in values],sort_keys=True,separators=(',',':')).encode()).hexdigest()
reg=j('data/metadata/E276_preregistration.json');freeze=j('data/metadata/E276_audit_registration.json');assert h('tools/verify_E276_ranked_similarity_order.py')==freeze['verifier_sha256']
for p,d in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert h(p)==d
assert not (O/'validation.json').exists()
with gzip.open(O/'order_records.jsonl.gz','rt',encoding='utf-8') as f:rows=[json.loads(s) for s in f]
pairs=j('results/E276/v1/pair_values.json');summary=j('results/E276/v1/summary.json');assert len(rows)==1440 and len(pairs)==30
corpora={'GRADIENT':[[6-k,1+k] for k in range(6)],'TWO_TOPIC':[[11+k,1] for k in range(3)]+[[1,11+k] for k in range(3)]}
assert list(summary['corpora'])==list(corpora);matrices=0;adjchecks=0;reversechecks=0
for name,v in corpora.items():
    matrix={(a,b):score(v[a],v[b]) for a in range(6) for b in range(6)};matrices+=36
    expected_pairs=[dict(corpus=name,pages=[a,b],squared_cosine=D(matrix[a,b])) for a in range(6) for b in range(a+1,6)]
    assert [r for r in pairs if r['corpus']==name]==expected_pairs
    profile=sorted([matrix[a,b] for a in range(6) for b in range(a+1,6)],reverse=True);finger=fp(profile)
    rr=[r for r in rows if r['corpus']==name];assert [r['order'] for r in rr]==[list(p) for p in itertools.permutations(range(6))]
    scores=[];by={tuple(r['order']):r for r in rr}
    for row in rr:
        order=row['order'];ordered_pairs=sorted([matrix[order[a],order[b]] for a in range(6) for b in range(a+1,6)],reverse=True)
        assert ordered_pairs==profile and row['profile_sha256']==fp(ordered_pairs)==finger
        adj=sum([matrix[order[i],order[i+1]] for i in range(5)],Fraction());adjchecks+=5
        assert row['adjacent_squared_cosine_sum']==D(adj) and row['adjacent_squared_cosine_mean']==D(adj/5)
        switches=None if name=='GRADIENT' else len([i for i in range(5) if (order[i]<3)!=(order[i+1]<3)])
        assert row['topic_switches']==switches
        assert by[tuple(order[::-1])]['adjacent_squared_cosine_sum']==D(adj);reversechecks+=1;scores.append(adj)
    lo,hi=min(scores),max(scores);maxima=[r['order'] for r,s in zip(rr,scores) if s==hi];minima=[r['order'] for r,s in zip(rr,scores) if s==lo];s=summary['corpora'][name]
    assert s['permutations']==720 and s['unique_profiles']==1 and s['profile']==finger and s['profile_values']==[D(q) for q in profile]
    assert (s['min_adjacent_sum'],s['max_adjacent_sum'],s['range_adjacent_sum'])==(D(lo),D(hi),D(hi-lo)) and hi>lo
    assert s['maximizing_orders']==maxima and s['minimum_orders']==minima and len(maxima)>=2 and all(p[::-1] in maxima for p in maxima)
    expected_reference={k:x for k,x in by[tuple(range(6))].items() if k!='corpus'};assert s['reference']==expected_reference
    assert s['reversals_equal'] and s['optimizer_direction_ambiguous']
    if name=='TWO_TOPIC':
        expected_alternating={k:x for k,x in by[(0,3,1,4,2,5)].items() if k!='corpus'};assert s['alternating']==expected_alternating
        assert s['reference']['topic_switches']==1 and s['alternating']['topic_switches']==5 and s['reference']['profile_sha256']==s['alternating']['profile_sha256']
assert len(summary['predictions'])==5 and all(summary['predictions'].values()) and summary['joint_control_pass']
suite=unittest.defaultTestLoader.discover('tests',pattern='test_ranked_page_similarity.py');test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful() and test.testsRun==16
prior=prior_checks();out=dict(status='pass',verifier_sha256=h('tools/verify_E276_ranked_similarity_order.py'),fixtures=16,independent_matrix_entries=matrices,independent_unordered_pairs=30,order_records=1440,adjacent_pair_terms=adjchecks,reversal_checks=reversechecks,all_profiles_order_scores_optimizer_ties_and_predictions_exact=True,not_published_curve_replication=True,no_native_or_chronology_or_semantics_claim=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-T)
(O/'validation.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(dict(status='verified',orders=1440,adjacent_terms=adjchecks))
