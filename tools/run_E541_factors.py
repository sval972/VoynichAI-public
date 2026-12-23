from pathlib import Path
from itertools import product
import sys,subprocess,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.local_factor_diagnostics import mobius,local_footprint
p=load('data/metadata/E541_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E541/v1');o.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest','tests.test_local_factor_diagnostics'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr
toy=[]
for n in range(5):
    strings=list(product([0,1],repeat=n))
    for a in strings:
        for b in strings:
            for order in range(6):
                got=local_footprint(a,b,order);pa=[-1]*order+list(a)+[-2];pb=[-1]*order+list(b)+[-2];wanted=[i for i in range(n+1) if pa[i:i+order+1]!=pb[i:i+order+1]];assert got==wanted;toy.append(dict(base=list(a),alternate=list(b),order=order,footprint=got))
assert len(toy)==2046;dump(o/'complete_footprint_cases.json',toy)
bridge=load('results/E540/v1/audit_key_reading_bridge.json');truth=load('results/E498/v1/case_0.json')['input']['actual_observed_key'];actual=dict(truth);factors=[]
for units in [(52,),(58,59),(101,),(174,)]:
    choices={tuple(dict(row['key'])[u] for u in units) for row in bridge};origin=tuple(actual[u] for u in units);assert len(choices)==2 and origin in choices;alternate=next(v for v in choices if v!=origin);factors.append(dict(units=list(units),actual_values=list(origin),alternate_values=list(alternate)))
def signature(key):return tuple(tuple(pair) for pair in key)
lookup={signature(row['key']):row for row in bridge};cube=[]
for mask in range(16):
    key=dict(actual)
    for i,factor in enumerate(factors):
        if mask>>i&1:key.update(zip(factor['units'],factor['alternate_values']))
    row=lookup.get(tuple(sorted(key.items())));cube.append(dict(mask=mask,key=[[u,v] for u,v in sorted(key.items())],identity=row['identity'] if row else None,events=row['scored_events'] if row else None))
P1=all(r['identity'] is not None for r in cube) and {r['identity'] for r in cube}=={r['identity'] for r in bridge};dump(o/'factor_cube.json',dict(factors=factors,cube=cube,P1_exact_complete_four_factors=P1))
if not P1:dump(o/'summary.json',dict(P1=False,P2='NOT_EVALUATED_FACTOR_FAILURE'));raise SystemExit(0)
by_mask={r['mask']:lookup[signature(r['key'])] for r in cube};actual_row=by_mask[0];model=load('results/E522/v1/frozen_fitted_model.json');codes={c:i for i,c in enumerate(model['alphabet'])};unknown=model['unknown'];scores=load('results/E540/v1/all_scores.json');score_by={(r['identity'],r['order']):r for r in scores};selected=[r['mask'] for r in cube if r['events']==by_mask[0]['scored_events']];expected_masks=[m for m in range(16) if not m&2];equal_subset=sorted(selected)==expected_masks;local_factors=[0,2,3];diagnostics=[];effects=[]
for factor_index,factor in enumerate(factors):
    row=by_mask[1<<factor_index];changed=[dict(word_index=i,actual=a,alternate=b) for i,(a,b) in enumerate(zip(actual_row['words'],row['words'])) if a!=b];effects.append(dict(factor_index=factor_index,**factor,changed_words=changed))
for order in [0,2,5]:
    footprints={}
    for fi in local_factors:
        positions=[]
        for a,b in zip(actual_row['segments'],by_mask[1<<fi]['segments']):
            x=[codes.get(c,unknown) for c in a['text']];y=[codes.get(c,unknown) for c in b['text']]
            positions.extend([[a['line_index'],position] for position in local_footprint(x,y,order)])
        footprints[fi]=positions
    overlaps=[]
    for ai,a in enumerate(local_factors):
        for b in local_factors[ai+1:]:overlaps.append(dict(factors=[a,b],overlap=sorted(set(map(tuple,footprints[a]))&set(map(tuple,footprints[b])))))
    for field in ['total_log_probability','mean_log_probability']:
        values={m:score_by[by_mask[sum((1<<fi) for j,fi in enumerate(local_factors) if m>>j&1)]['identity'],order][field] for m in range(8)};coeff=mobius(values,3);high=max(abs(value) for mask,value in coeff.items() if mask.bit_count()>1);residuals={m:values[m]-values[0]-math.fsum(values[1<<i]-values[0] for i in range(3) if m>>i&1) for m in range(8)};maximum=max(map(abs,residuals.values()));gains=[values[1<<i]-values[0] for i in range(3)];best=max(values.values());winners=[m for m,value in values.items() if abs(value-best)<=1e-8];diagnostics.append(dict(order=order,field=field,values=[[m,v] for m,v in values.items()],mobius_coefficients=[[m,v] for m,v in coeff.items()],max_higher_interaction=high,max_additive_residual=maximum,additive=high<=1e-7 and maximum<=1e-7,local_factor_indices=local_factors,one_factor_gains=gains,actual_strict_best=all(v< -1e-8 for v in gains),best_local_masks=winners,footprints={str(k):v for k,v in footprints.items()},overlaps=overlaps,disjoint=not any(r['overlap'] for r in overlaps)))
dump(o/'unit_factor_word_effects.json',effects);dump(o/'local_score_and_footprint_diagnostics.json',diagnostics);dump(o/'summary.json',dict(status='pass_execution_explanatory_only',P1_exact_four_factor_family=P1,equal_length_subset_is_actual_swap_state=equal_subset,P2_additive_disjoint=equal_subset and all(r['additive'] and r['disjoint'] for r in diagnostics),toy_footprint_cases=2046,fixtures=12,score_refit_or_new_scoring=False,no_native_inference=True));print([(r['order'],r['field'],r['one_factor_gains'],r['additive'],r['disjoint']) for r in diagnostics],flush=True)
