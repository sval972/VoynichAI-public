from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import Counter
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E234/v1');reg=load('data/metadata/E234_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_length_scaling_certificates'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 16 tests' in q.stderr
rows=load(O/'rows.json');assert len(rows)==192;seen=set();equal_length=changes=0
# Independent integer powers/crossproducts, not production Fraction scaler.
for z in rows:
    old=next(r for r in load(z['source_file']) if(r['case_id'],r['arm'])==(z['case_id'],z['arm']));T=old['known_truth_weight'];S=old['result']['selected_stream_weight'];a,b=z['per_letter'];Nt=old['target_length'];Ns=old['decoded_length'];tn=T[0]*a**Nt;td=T[1]*b**Nt;sn=S[0]*a**Ns;sd=S[1]*b**Ns;left=tn*sd;right=sn*td;relation='truth_above' if left>right else 'selected_above' if left<right else 'tie';truth=F(tn,td);selected=F(sn,sd)
    assert z['comparison']==dict(truth_mass=[truth.numerator,truth.denominator],selected_mass=[selected.numerator,selected.denominator],relation=relation);assert(z['truth_length'],z['selected_length'])==(Nt,Ns)
    base='truth_above' if T[0]*S[1]>S[0]*T[1] else 'selected_above' if T[0]*S[1]<S[0]*T[1] else 'tie';assert z['base_relation']==base
    if Nt==Ns:assert relation==base;equal_length+=1
    if z['per_letter']==[1,1]:assert relation==base
    changes+=relation!=base;key=(z['case_id'],z['arm'],tuple(z['per_letter']));assert key not in seen;seen.add(key)
export=load('results/E221/v1/context_weights.json');normalized=[]
for model in ('LA','EN'):
    w={tuple(z['term']):F(*z['weight'])/23 for z in export[model]['3']};assert sum(w[(a,)] for a in range(23))==1
    for a in range(23):assert sum(w[a,b] for b in range(23))==1
    for a,b in product(range(23),repeat=2):assert sum(w[a,b,c] for c in range(23))==1
    normalized.append(dict(model=model,start_rows=1,pair_rows=23,triple_rows=529,all_conditional_row_sums_exact_one=True))
# Complete tiny positive character model: scaled start4/5
# and unit pair make each4/5, versus one b path6/5. Multiplying every
# character by1/2 changes combined mode aa8/5>b6/5 to aa2/5<b3/5.
toy=dict(scaled={'aa':F(8,5),'b':F(6,5)},normalized={'aa':F(2,5),'b':F(3,5)},scaled_winner='aa',normalized_winner='b',proper_start_probabilities=[F(2,5),F(3,5)],proper_pair_rows=[[F(1,2),F(1,2)],[F(1,2),F(1,2)]])
assert toy['scaled']['aa']>toy['scaled']['b'] and toy['normalized']['aa']<toy['normalized']['b'];toyjson={k:{a:[v.numerator,v.denominator] for a,v in x.items()} if isinstance(x,dict) else x for k,x in toy.items() if k not in ('proper_start_probabilities','proper_pair_rows')};dump(O/'toy_counterexample.json',toyjson)
stats=[]
for lang in ('LA','EN'):
    for kind in ('natural','shuffled'):
        for rate in ('0','0.03'):
            for arm in ('MATCHING_TRIGRAM','OTHER_LANGUAGE_TRIGRAM'):
                for scale in ([1,23],[1,1],[23,1]):
                    rr=[z for z in rows if(z['language'],z['kind'],z['rate'],z['arm'],z['per_letter'])==(lang,kind,rate,arm,scale)];assert len(rr)==4
                    stats.append(dict(language=lang,kind=kind,rate=rate,arm=arm,per_letter=scale,messages=4,candidate_relation_counts=dict(Counter(z['comparison']['relation'] for z in rr)),changed_from_base=sum(z['comparison']['relation']!=z['base_relation'] for z in rr),wrong_selected_above=sum(not z['exact'] and z['comparison']['relation']=='selected_above' for z in rr),unequal_length_messages=sum(z['truth_length']!=z['selected_length'] for z in rr)))
gg=dict(all192_integer_comparisons_exact=True,all_lambda_one_old_relations_exact=True,all_equal_length_rankings_invariant=True,conditional_model_rows_normalize_exactly=True,constructed_mode_reversal_exact=True,invalid_and_scaling_law_fixtures=True)
prior=prior_checks();dump(O/'strata.json',stats);dump(O/'summary.json',dict(gates=gg,joint_scaling_qualification=all(gg.values()),frozen_candidates=64,comparisons=192,equal_length_comparisons=equal_length,relations_changed_from_base=changes,conditional_row_checks=normalized,no_new_parse_or_global_ranking=True,no_probability_of_encoder_or_native_translation_claim=True));dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=16,production_scaler_imported=False,independent_integer_power_comparisons=192,conditional_rows_exact=1106,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
