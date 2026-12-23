"""Create a standalone paired verifier; original E233 verifier stays immutable."""
from pathlib import Path
import ast
p=Path('tools/verify_E233_unknown_key_full_cipher.py');text=p.read_text(encoding='utf-8')
def change(old,new,count=1):
    global text
    assert text.count(old)==count,(old,text.count(old),count);text=text.replace(old,new)
change("O=Path('results/E233/v1');reg=load('data/metadata/E233_preregistration.json')","O=Path('results/E236/v1');reg=load('data/metadata/E236_preregistration.json')")
change("'tests.test_exact_ngram_key'],capture_output=True", "'tests.test_exact_ngram_key','tests.test_E236_normalized_key_helpers','tests.test_E235_normalized_character_helpers'],capture_output=True")
change("'Ran 78 tests'", "'Ran 98 tests'")
change("F(*z['weight']) for z in export[m]['3']", "F(*z['weight'])/23 for z in export[m]['3']")
start=text.index("oldE226={r['request_id']:");end=text.index(';rows=[];',start)
text=text[:start]+"oldE233={r['request_id']:load(f'results/E233/v1/searches/{i:02d}.json')['result'] for i,r in enumerate(requests)};baseline_rows={r['request_id']:r for r in load('results/E233/v1/recovery_rows.json')};same_starts=0"+text[end:]
helper='''
def scale_serialized(value,N):return None if value is None else serialize(F(*value)/F(23)**N)
def rescaled_trial(old):
    new=json.loads(json.dumps(old));new['score']=scale_serialized(new['score'],480)
    for p in new['trajectory']:
        assert sum(map(len,p['selected_plaintexts']))==480
        for field in ('score','context_score','previous_frozen_candidate_score'):p[field]=scale_serialized(p[field],480)
    return new
def rescaled_records(old):
    out=json.loads(json.dumps(old))
    for r in out:
        assert len(r['selected_plaintext'])==120
        for field in ('total_weight','best_path_weight','selected_stream_weight'):r[field]=scale_serialized(r[field],120)
    return out
def rescaled_result(old):
    new=json.loads(json.dumps(old));new['selected_score']=scale_serialized(new['selected_score'],480);new['selected_records']=rescaled_records(new['selected_records'])
    for a in new['candidate_models'].values():
        a['selected_score']=scale_serialized(a['selected_score'],480);a['selected_records']=rescaled_records(a['selected_records']);a['restarts']=[rescaled_trial(t) for t in a['restarts']]
    return new
'''
change('\ndef context(streams,key,weights):',helper+'\ndef context(streams,key,weights):')
old='''        oldbaseline=oldE226[tr['source_request_id']]['candidate_models'][model]
        if r['rate']=='0':
            assert starts==oldbaseline['initial_keys']
            for t,old in zip(trials,oldbaseline['restarts']):
                assert t['key']==old['key'] and t['conditional_converged']==old['converged']
                assert [dict(key=p['key'],pair=p['pair'],ratio=serialize(p['previous_fixed_ratio'])) for p in t['trajectory']]==old['trajectory'];baseline+=1
        else:initialchanged+=starts[0]!=oldbaseline['initial_keys'][0]
'''
new='''        oldbaseline=oldE233[r['request_id']]['candidate_models'][model]
        assert starts==oldbaseline['initial_keys'];same_starts+=1
        if r['rate']=='0':
            for t,old in zip(trials,oldbaseline['restarts']):
                assert serialize(t)==rescaled_trial(old);baseline+=1
'''
change(old,new)
old="        old=oldE226[tr['source_request_id']];assert(model,key,winners)==(old['selected_model'],old['selected_key'],old['winning_models'])"
new="        old=oldE233[r['request_id']];assert(model,key,winners)==(old['selected_model'],old['selected_key'],old['winning_models']);assert s==rescaled_result(old)"
change(old,new)
change("    dump(O/'audit_progress.json'", "    prior=baseline_rows[r['request_id']];rows[-1].update(old_edit_errors=prior['edit_errors'],old_selected_model=prior['selected_model'],old_exact_request=prior['exact_request'],old_exact_source_messages=prior['exact_source_messages'],improved=edits<prior['edit_errors'],regressed=edits>prior['edit_errors'])\n    dump(O/'audit_progress.json'")
change('assert len(rows)==32 and len(modelrows)==64 and baseline==128 and conditionalneighbors==64768 and fullneighbors==506;stats=[]','assert len(rows)==32 and len(modelrows)==64 and baseline==128 and conditionalneighbors==64768 and fullneighbors==506 and same_starts==64;stats=[]')
change('\ndef natural(l):',"\nfor group in stats:\n    subset=[r for r in rows if(r['language'],r['kind'],r['rate'])==(group['language'],group['kind'],group['rate'])]\n    group.update(old_edit_errors=sum(r['old_edit_errors'] for r in subset),improved_requests=sum(r['improved'] for r in subset),regressed_requests=sum(r['regressed'] for r in subset))\ndef natural(l):")
old=next(line for line in text.splitlines() if line.startswith('gg=dict('))
new="gg=dict(zero_E233_all128trials_rescaled_selection_exact=True,natural_loss_ten_percent_each=all(natural(l)['CER']<=.1 for l in ('LA','EN')),all_natural_loss_truth_observed_keys_exact=all(r['truth_observed_key_agreement']==1 for r in rows if(r['kind'],r['rate'])==('natural','0.03')),all_natural_loss_models_correct=all(r['model_correct_for_natural'] for r in rows if(r['kind'],r['rate'])==('natural','0.03')),all_registered_conditional_converged=all(r['all_conditional_converged'] for r in rows),source_interface_starts_score_metrics_exact=True,no_worse_natural_loss_each=all(natural(l)['edit_errors']<=natural(l)['old_edit_errors'] for l in ('LA','EN')),strict_pooled_natural_loss_improvement=sum(natural(l)['edit_errors'] for l in ('LA','EN'))<sum(natural(l)['old_edit_errors'] for l in ('LA','EN')))"
change(old,new)
change('joint_unknown_key_full_cipher_gate=all(gg.values())','joint_paired_key_gate=all(gg.values())')
change('zero_E226_baseline_trials=128','zero_E233_rescaled_baseline_trials=128')
change('loss_model_frequency_starts_different_from_zero=initialchanged','same_rate_model_start_lists_exact_E233=same_starts')
change('fixtures=78','fixtures=98')
change('zero_E226_baseline_trials_exact=128','zero_E233_entire_rescaled_trial_and_selection_exact=128')
ast.parse(text);dest=Path('tools/verify_E236_normalized_unknown_key.py');assert not dest.exists();dest.write_text(text,encoding='utf-8')
print(dict(status='standalone_verifier_created',base_E233_preserved=True,same_rate_starts_and_scaled_zero_complete_objects=True))
