from pathlib import Path
import sys,json,gzip,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E481_preregistration.json');f=load('data/metadata/E481_completed_outputs_binding_v1.json')
verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E481_FULL_SOURCE_PREDICTIONS')
o=Path('results/E481/v1');assert not (o/'independent_full_source_audit.json').exists()
body=json.loads(gzip.decompress(Path(p['source']).read_bytes()).decode('utf8'));pack=body['views']['BASE_MARK']
source=load('results/E475/v1/selected_systems.json')[1];original=set(source['source_word_indices'])
record=next(v for v in load('results/E480/v1/refinement_records.json') if v['system_id']==1)
anchors={v['source_word_index'] for v in record['arms']['correct']['steps']}
assert not original&anchors
case=load('results/E475/v1/system_01.json')['cases'][0];assert case['status']=='COMPLETE'
keys={name:[dict(case['solutions'][i]) for i in arm['remaining_key_indices']] for name,arm in record['arms'].items()}
domain={u for u,v in source['observed_truth_key']};actual=load(o/'complete_source_word_ledger.json');expected=[]
fits={name:[True]*len(values) for name,values in keys.items()};checks=0
for index,encoded in enumerate(pack['encoded']):
    word=''.join(pack['key'][u] for u in encoded)
    source_role='ORIGINAL_CRIB' if index in original else 'ADDITIONAL_ANCHOR' if index in anchors else 'NON_ANCHOR'
    outputs={}
    for name,values in keys.items():
        missing=sorted(set(encoded)-domain);predictions=[]
        if not missing:
            for ki,key in enumerate(values):
                prediction=''.join(key[u] for u in encoded);checks+=1
                fits[name][ki]=fits[name][ki] and prediction==word
                if prediction not in predictions:predictions.append(prediction)
        predictions.sort()
        classification='UNSEEN_UNIT_ABSTAIN' if missing else 'MODEL_UNIQUE_READING' if len(predictions)==1 else 'AMBIGUOUS_PROVED_BY_CANDIDATES'
        outputs[name]=dict(classification=classification,unseen_units=missing,candidate_readings=predictions,
                           certified_model_unique_reading=classification=='MODEL_UNIQUE_READING',truth_in_candidates=word in predictions)
    expected.append(dict(source_word_index=index,source_role=source_role,encoded=encoded,truth=word,
                         prior_length_scope=len(encoded)<=8 and len(word)<=24,outputs=outputs))
assert len(actual)==len(expected)==718 and actual==expected
summary=load(o/'summary.json');summaries={}
for name,values in keys.items():
    non=[r for r in expected if r['source_role']=='NON_ANCHOR']
    covered=[r for r in non if not r['outputs'][name]['unseen_units']]
    summaries[name]=dict(keys=len(values),non_anchor_queries=len(non),non_anchor_covered=len(covered),
      non_anchor_abstentions=len(non)-len(covered),
      non_anchor_classifications=dict(collections.Counter(r['outputs'][name]['classification'] for r in non)),
      non_anchor_true_not_in_candidates=sum(not r['outputs'][name]['truth_in_candidates'] for r in covered),
      covered_outside_prior_length_scope=sum(not r['prior_length_scope'] for r in covered),
      full_covered_source_key_fits=fits[name])
assert summary['arms']==summaries and summary['original_cribs']==12 and summary['additional_anchors']==4
assert 'Ran 14 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8')
verify_bindings(f['bindings'])
dump(o/'independent_full_source_audit.json',dict(status='pass',source_words=718,
 direct_key_word_checks=checks,all_roles_scope_flags_predictions_and_counts_reconstructed=True,
 full_covered_fit_not_native_language_evidence=True))
print(load(o/'independent_full_source_audit.json'))
