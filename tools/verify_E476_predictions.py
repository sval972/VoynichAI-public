from pathlib import Path
import sys,json,gzip,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E476_preregistration.json');f=load('data/metadata/E476_completed_outputs_binding_v1.json')
verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E476_CONTINUATION')
o=Path('results/E476/v1');assert not (o/'independent_prediction_audit.json').exists()
systems=load('results/E475/v1/selected_systems.json');allrows=[];summaries=[];key_word_checks=0
for sid,system in enumerate(systems):
    body=json.loads(gzip.decompress(Path(p['cohort'][sid//3]['path']).read_bytes()).decode('utf8'))
    pack=body['views'][p['modes'][sid%3]]
    words=[]
    for sequence in pack['encoded']:words.append(''.join(pack['key'][u] for u in sequence))
    indices=[]
    for i in range(system['source_word_indices'][-1]+1,len(words)):
        if len(pack['encoded'][i])<=8 and len(words[i])<=24:indices.append(i)
    prior=load('results/E475/v1/system_'+str(sid).zfill(2)+'.json')['cases'][0]
    assert prior['control']=='correct'
    keys=[dict(k) for k in prior['solutions']]
    observed={u for u,v in system['observed_truth_key']}
    actual=load(o/('system_'+str(sid).zfill(2)+'.json'));assert len(actual)==len(indices)
    expected=[]
    for pos,index in enumerate(indices):
        encoded=pack['encoded'][index];missing=sorted({u for u in encoded if u not in observed})
        strings=[]
        if not missing:
            for key in keys:
                value=''.join(key[u] for u in encoded);key_word_checks+=1
                if value not in strings:strings.append(value)
        strings.sort()
        if missing:label='UNSEEN_UNIT_ABSTAIN'
        elif not strings:label='UNKNOWN_NO_RETURNED_KEYS' if prior['status']=='CENSORED' else 'NO_MODEL_KEYS'
        elif len(strings)>1:label='AMBIGUOUS_PROVED_BY_CANDIDATES'
        elif prior['status']=='COMPLETE':label='MODEL_UNIQUE_READING'
        else:label='PARTIAL_LIST_UNANIMITY_UNCERTIFIED'
        wrong=words[indices[(pos+1)%len(indices)]]
        row=dict(classification=label,unseen_units=missing,candidate_readings=strings,
                 certified_model_unique_reading=label=='MODEL_UNIQUE_READING',
                 system_id=sid,source_word_index=index,encoded=encoded,truth=words[index],
                 wrong_target=wrong,truth_in_candidates=words[index] in strings,
                 wrong_target_in_candidates=wrong in strings)
        expected.append(row)
    assert expected==actual;allrows.extend(expected)
    counts=collections.Counter(r['classification'] for r in expected)
    summaries.append(dict(system_id=sid,name=system['name'],mode=system['mode'],
      queries=len(expected),classifications=dict(counts),
      partial_unanimity_wrong=sum(r['classification']=='PARTIAL_LIST_UNANIMITY_UNCERTIFIED' and not r['truth_in_candidates'] for r in expected),
      complete_unique_correct=sum(r['certified_model_unique_reading'] and r['truth_in_candidates'] for r in expected),
      wrong_target_unique_hits=sum(r['certified_model_unique_reading'] and r['wrong_target_in_candidates'] for r in expected)))
s=load(o/'summary.json');assert s['systems']==summaries and s['total_queries']==len(allrows)
assert s['classifications']==dict(collections.Counter(r['classification'] for r in allrows))
for name in ['partial_unanimity_wrong','complete_unique_correct','wrong_target_unique_hits']:
    assert s[name]==sum(v[name] for v in summaries)
assert all(r['candidate_readings']==[r['truth']] for r in allrows if r['certified_model_unique_reading'])
assert 'Ran 10 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8')
verify_bindings(f['bindings'])
dump(o/'independent_prediction_audit.json',dict(status='pass',systems=12,queries=len(allrows),
 direct_key_word_reconstructions=key_word_checks,
 all_source_indices_candidates_classifications_and_controls_verified=True,
 TRAIN_continuation_not_pristine_validation=True,native_values=False))
print(load(o/'independent_prediction_audit.json'))
