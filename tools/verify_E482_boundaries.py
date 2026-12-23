from pathlib import Path
import sys,collections,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E482_preregistration.json');f=load('data/metadata/E482_completed_outputs_binding_v1.json')
verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E482_BOUNDARY_DIAGNOSIS')
o=Path('results/E482/v1');assert not (o/'independent_boundary_audit.json').exists()
source=load('results/E481/v1/complete_source_word_ledger.json')
truth=dict(load('results/E475/v1/selected_systems.json')[1]['observed_truth_key'])
case=load('results/E475/v1/system_01.json')['cases'][0]
record=next(v for v in load('results/E480/v1/refinement_records.json') if v['system_id']==1)
models=load(o/'complete_boundary_diagnostic.json');position=0;covered=0
for arm,retention in record['arms'].items():
    for ordinal,index in enumerate(retention['remaining_key_indices']):
        key=dict(case['solutions'][index]);different=sorted(u for u in truth if truth[u]!=key[u])
        differences=[dict(unit=u,true_expansion=truth[u],candidate_expansion=key[u]) for u in different]
        model=models[position];position+=1
        assert model['arm']==arm and model['retained_ordinal']==ordinal and model['original_key_index']==index
        assert model['differing_expansions']==differences;expected=[]
        for v in source:
            units=v['encoded'];missing=sorted(u for u in set(units) if u not in truth)
            used=sorted(set(units)&set(different));t=c=tb=cb=None
            if missing:classification='UNSEEN_UNIT_ABSTAIN'
            else:
                pieces=[truth[u] for u in units];other=[key[u] for u in units]
                t=''.join(pieces);c=''.join(other)
                tb=[0]+list(itertools.accumulate(map(len,pieces)))
                cb=[0]+list(itertools.accumulate(map(len,other)));covered+=1
                assert t==v['truth']
                if not different:classification='IDENTICAL_KEY_VALUES'
                elif not used:classification='DIFFERENCES_NOT_EXERCISED'
                elif t!=c:classification='CHANGED_WORD_READING'
                else:assert tb!=cb;classification='BOUNDARY_SHIFT_MASKED_IN_WORD'
            d=dict(classification=classification,different_units=different,differing_units_in_sequence=used,
             unseen_units=missing,true_reading=t,candidate_reading=c,true_boundaries=tb,candidate_boundaries=cb)
            expected.append(dict(source_word_index=v['source_word_index'],source_role=v['source_role'],diagnostic=d))
        assert model['rows']==expected
        counts=dict(collections.Counter(v['diagnostic']['classification'] for v in expected if v['source_role']=='NON_ANCHOR'))
        assert counts==model['non_anchor_counts']
s=load(o/'summary.json');assert position==s['models']==3 and s['source_words']==len(source)==718
assert s['summaries']==[{k:v for k,v in model.items() if k!='rows'} for model in models]
assert 'Ran 6 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8')
verify_bindings(f['bindings'])
dump(o/'independent_boundary_audit.json',dict(status='pass',source_words=718,models=3,
 all_word_model_records=2154,covered_word_boundary_reconstructions=covered,
 all_literal_expansions_roles_boundaries_and_counts_verified=True,
 physical_glyph_or_sound_truth=False))
print(load(o/'independent_boundary_audit.json'))
