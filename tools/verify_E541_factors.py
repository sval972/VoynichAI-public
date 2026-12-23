from pathlib import Path
from itertools import product
import sys,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E541_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E541_output_binding_v1.json')['bindings']);o=Path('results/E541/v1');toy=load(o/'complete_footprint_cases.json');assert len(toy)==2046
for row in toy:
    a,b,k=row['base'],row['alternate'],row['order'];assert len(a)==len(b);left=[-1]*k+a+[-2];right=[-1]*k+b+[-2];assert row['footprint']==[i for i in range(len(a)+1) if left[i:i+k+1]!=right[i:i+k+1]]
cube=load(o/'factor_cube.json');bridge=load('results/E540/v1/audit_key_reading_bridge.json');by_identity={r['identity']:r for r in bridge};truth=dict(load('results/E498/v1/case_0.json')['input']['actual_observed_key']);factors=cube['factors'];assert [f['units'] for f in factors]==[[52],[58,59],[101],[174]]
for row in cube['cube']:
    wanted=dict(truth)
    for i,factor in enumerate(factors):
        assert factor['actual_values']==[truth[u] for u in factor['units']]
        if row['mask']>>i&1:wanted.update(zip(factor['units'],factor['alternate_values']))
    assert row['key']==[[u,v] for u,v in sorted(wanted.items())] and by_identity[row['identity']]['key']==row['key']
assert {r['identity'] for r in cube['cube']}==set(by_identity) and len(cube['cube'])==16
by_mask={r['mask']:by_identity[r['identity']] for r in cube['cube']};scores={(r['identity'],r['order']):r for r in load('results/E540/v1/all_scores.json')};origin=by_mask[0];expected={m for m in range(16) if not m&2};assert {m for m,r in by_mask.items() if r['scored_events']==origin['scored_events']}==expected
model=load('results/E522/v1/frozen_fitted_model.json');codes={c:i for i,c in enumerate(model['alphabet'])};unknown=model['unknown'];checked=0
for diag in load(o/'local_score_and_footprint_diagnostics.json'):
    order,field=diag['order'],diag['field'];values={}
    for mask in range(8):
        full=(mask&1)+((mask&2)<<1)+((mask&4)<<1);values[mask]=scores[by_mask[full]['identity'],order][field]
    assert diag['values']==[[m,v] for m,v in values.items()]
    coefficients={}
    for mask in range(8):
        terms=[]
        for subset in range(8):
            if subset&mask==subset:terms.append((-1)**(mask.bit_count()-subset.bit_count())*values[subset])
        coefficients[mask]=math.fsum(terms)
    assert all(math.isclose(v,dict(diag['mobius_coefficients'])[m],abs_tol=1e-8) for m,v in coefficients.items())
    gains=[values[1<<i]-values[0] for i in range(3)];residual=max(abs(values[m]-(values[0]+sum(gains[i] for i in range(3) if m>>i&1))) for m in range(8));high=max(abs(v) for m,v in coefficients.items() if m.bit_count()>1);assert diag['additive']==(residual<=1e-7 and high<=1e-7)
    footprints={}
    for fi in [0,2,3]:
        support=[]
        for a,b in zip(origin['segments'],by_mask[1<<fi]['segments']):
            x=[codes.get(c,unknown) for c in a['text']]+[model['end']];y=[codes.get(c,unknown) for c in b['text']]+[model['end']];assert len(x)==len(y);left=[-1]*order+x;right=[-1]*order+y
            support.extend([[a['line_index'],j] for j in range(len(x)) if left[j:j+order+1]!=right[j:j+order+1]])
        footprints[str(fi)]=support
    assert footprints==diag['footprints'];sets=[set(map(tuple,footprints[str(fi)])) for fi in [0,2,3]];disjoint=all(not a&b for i,a in enumerate(sets) for b in sets[i+1:]);assert disjoint==diag['disjoint'];checked+=1
effects=load(o/'unit_factor_word_effects.json')
for row in effects:
    alternate=by_mask[1<<row['factor_index']];expected=[dict(word_index=i,actual=a,alternate=b) for i,(a,b) in enumerate(zip(origin['words'],alternate['words'])) if a!=b];assert row['changed_words']==expected
dump(o/'independent_factor_footprint_audit.json',dict(status='pass',toy_window_cases=2046,complete_factor_keys=16,diagnostics=checked,word_effect_factors=4,no_production_diagnostic_import=True,probabilities_previously_audited_E540=True,no_new_scores_or_native_input=True))
