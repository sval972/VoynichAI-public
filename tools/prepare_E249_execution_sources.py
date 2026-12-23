"""Create new E249 drivers from preserved E246 qualification, never mutate E246."""
from pathlib import Path
run=Path('tools/run_E246_supplied_length_key.py').read_text(encoding='utf-8').replace('E246','E249').replace('>3600','>5400').replace('requests=4,trials=32','requests=16,trials=128')
run=run.replace("dict(requests=16,trials=128,seconds=time.perf_counter()-begin,extra_supplied_length=True,no_native_or_broad_generalization=True)","dict(requests=16,trials=128,seconds=time.perf_counter()-begin,extra_supplied_length=True,broader_adaptive_groups=True,no_native_or_fresh_heldout=True)")
# Restore the qualified shared helper import; no duplicated evaluator.
run=run.replace('from tools.E249_supplied_length_key_helpers import solve','from tools.E246_supplied_length_key_helpers import solve')
p=Path('tools/run_E249_broader_supplied_length_key.py');assert not p.exists();p.write_text(run,encoding='utf-8')
v=Path('tools/verify_E246_supplied_length_key.py').read_text(encoding='utf-8').replace("O=Path('results/E246/v1');reg=load('data/metadata/E246_preregistration.json')","O=Path('results/E249/v1');reg=load('data/metadata/E249_preregistration.json')")
start=v.index("catalog={g:sorted(ps)");end=v.index("export=load(",start)
v=v[:start]+'''catalog={g:sorted(ps) for g,ps in catalog.items()}
from hashlib import sha256
sourcecases=load('results/E243/v1/cases.json');selectedgroups=load('results/E243/v1/candidate_groups.json');roles=load('results/E212/v2/roles_frozen.json');oldkeys=[tr for tr in load('results/E223/v1/audit_only_truth.json') if tr['size']=='POOLED' and tr['kind']=='natural'];oldcommon=load('results/E226/v1/common_random_starts.json');expected=[]
assert len(oldkeys)==8
for tr in oldkeys:
    perm=tr['plaintext_to_symbol'];assert sorted(perm)==list(range(23)) and all(tr['truth_key'][perm[j]]==j for j in range(23));basis={g:sorted(''.join(letters[perm[rank[a]]] for a in p) for p in ps) for g,ps in catalog.items()}
    for rate in ('0','0.03'):
        src=[c for c in sourcecases if(c['message']['language'],c['message']['kind'],c['rate'])==(tr['language'],'natural',rate)];assert len(src)==4
        groups=next(c['selected_groups'] for c in selectedgroups if c['language']==tr['language']);assert [c['message']['group'] for c in src]==groups
        for c in src:
            assert sha(c['original_source_file'])==c['original_source_sha256'] and all(row['result']['tokens']==c['tokens'] for row in load(c['original_source_file'])) and c['message']['group'] not in roles[tr['language']]['context_fit']
        texts=[c['message']['truth'] for c in src];assert all(len(t)==120 for t in texts);obs=sorted({perm[rank[a]] for t in texts for a in t});rid=sha256(('E249_broader|'+tr['request_id']+'|'+rate).encode()).hexdigest()[:24]
        request=dict(request_id=rid,book=basis,streams=[c['tokens'] for c in src],rate=rate,lengths=[120]*4)
        ledger=dict(request_id=rid,source_key_request_id=tr['request_id'],language=tr['language'],kind='natural',replicate=tr['replicate'],rate=rate,source_case_ids=[c['case_id'] for c in src],source_files=[c['original_source_file'] for c in src],source_sha256=[c['original_source_sha256'] for c in src],source_units=[c['original_source_unit'] for c in src],source_message_ids=[c['message']['message_id'] for c in src],source_groups=[c['message']['group'] for c in src],truth_streams=texts,truth_key=tr['truth_key'],plaintext_to_symbol=perm,truth_observed_symbols=obs,role='AUDIT_ONLY_NOT_SOLVER_INPUT')
        expected.append((request,ledger,oldcommon[tr['request_id']]))
expected.sort(key=lambda z:z[0]['request_id']);requests=load(O/'requests.json');ledger=load(O/'audit_only_truth.json');common=load(O/'common_random_starts.json');assert len(expected)==16 and requests==[r for r,tr,c in expected] and ledger==[tr for r,tr,c in expected] and common=={r['request_id']:c for r,tr,c in expected}
''' + v[end:]
v=v.replace("baseline_recovery={r['request_id']:r for r in load('results/E236/v1/recovery_rows.json')}\n",'')
a=v.index("    tr=entry['truth'];oldindex=");b=v.index(";s=load(O/f'searches",a)
v=v[:a]+"    tr=entry"+v[b:]
v=v.replace("==first==old['uniform_first_base_reading']","==first").replace("==saved['initial_keys']==old['candidate_models'][model]['initial_keys']","==saved['initial_keys']")
v=v.replace("        if r['rate']=='0':assert serialize(trials)==old['candidate_models'][model]['restarts'];zero_trials+=4\n",'')
a=v.index("        if r['rate']=='0':\n            before=old['candidate_models']");b=v.index('        truth_score=None;',a);v=v[:a]+v[b:]
a=v.index("    if r['rate']=='0':assert (model,chosen");b=v.index("    texts=[rr['selected_plaintext']",a);v=v[:a]+v[b:]
v=v.replace(";before=baseline_recovery[r['request_id']]",'').replace('original_request_index=oldindex,','replicate=tr[\'replicate\'],').replace("old_edit_errors=before['edit_errors'],improved=edits<before['edit_errors'],regressed=edits>before['edit_errors'],",'known_key_edit_errors=0,')
v=v.replace('>3600','>5400')
a=v.index('assert (trials_checked,zero_trials,neighbors');v=v[:a]+'''assert (trials_checked,neighbors,full_candidates,numeric_records)==(128,32384,96,128);loss=[r for r in rows if r['rate']=='0.03'];zero=[r for r in rows if r['rate']=='0'];assert len(loss)==len(zero)==8
gates=dict(all_eight_zero_requests_exact=all(r['exact_request'] for r in zero),all_zero_truth_observed_keys_exact=all(r['observed_key_exact'] for r in zero),each_loss_one_percent=all(r['edit_errors']*100<=480 for r in loss),all_loss_truth_observed_keys_exact=all(r['observed_key_exact'] for r in loss),all_loss_closed_set_profiles_correct=all(r['model_correct'] for r in loss),all128_conditional_stops=all(r['all_conditional_converged'] for r in rows),all_eight_loss_requests_exact=all(r['exact_request'] for r in loss),all_matching_true_key_parses_exact_and_supplied_lengths_respected=all(m['known_key_bestpath_exact'] for m in modelrows if m['matching']) and all(len(t)==120 for r in rows for t in r['selected_plaintexts']))
prior=prior_checks();dump(O/'recovery_rows.json',rows);dump(O/'model_rows.json',modelrows);dump(O/'full_subset_diagnostics.json',subset);s=dict(gates=gates,joint_broader_supplied_length_key_gate=all(gates.values()),requests=16,trials=128,distinct_passages=8,supplied_lengths=[120]*4,pooled_loss_edits=sum(r['edit_errors'] for r in loss),loss_target_characters=3840,no_full_neighborhood_or_global_claim=True,adaptive_reused_sourceworks=True,no_native_or_inferred_length_claim=True);dump(O/'summary.json',s);dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=145,source_key_start_request_length_reconstruction_exact=True,shared_qualified_trials=128,independent_literal_trajectory_points=points,independent_conditional_neighbors=32384,independent_full_subset_keys=96,independent_numeric_endpoint_message_records=128,length_conditioned_support_independent=True,profile_metrics_gates_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(s)
'''
p=Path('tools/verify_E249_broader_supplied_length_key.py');assert not p.exists();p.write_text(v,encoding='utf-8')
reg=Path('tools/register_E246_supplied_length_key.py').read_text(encoding='utf-8')
reg=reg.replace("assert load('results/E245/v1/validation.json')['status']=='pass'","assert load('results/E244/v1/validation.json')['status']=='pass' and load('results/E246/v1/validation.json')['status']=='pass'")
reg=reg.replace("O=Path('results/E246/v1')","O=Path('results/E249/v1')")
a=reg.index("code=['tools/E246_supplied_length_key_helpers.py'");b=reg.index(';inputs=',a)
reg=reg[:a]+"code=['tools/prepare_E249_execution_sources.py','tools/prepare_E249_broader_supplied_length_key.py','tools/run_E249_broader_supplied_length_key.py','tools/verify_E249_broader_supplied_length_key.py','tools/register_E249_broader_supplied_length_key.py']"+reg[b:]
a=reg.index(';inputs=');b=reg.index('\nfor p in code:',a)
old_inputs=reg[a:b]
# Retain the kernel/test inputs, add the prepared broader batch and fixed replica/start ledgers.
old_inputs=old_inputs[:old_inputs.index("+[p.as_posix()")]
new="+['results/E243/report_artifact_manifest.json','results/E243/v1/cases.json','results/E243/v1/candidate_groups.json','results/E212/v2/roles_frozen.json','results/E244/report_artifact_manifest.json','results/E244/v1/validation.json','results/E246/report_artifact_manifest.json','tools/E246_supplied_length_key_helpers.py','tests/test_E246_supplied_length_key_helpers.py','results/E223/v1/audit_only_truth.json','results/E226/v1/common_random_starts.json','tools/E216_channel_helpers.py']"
reg=reg[:a]+old_inputs+new+reg[b:]
reg=reg.replace("protocol='experiments/E246_supplied_length_key_protocol_v1.md'","protocol='experiments/E249_broader_supplied_length_hidden_key_protocol_v1.md'").replace("Path('data/metadata/E246_preregistration.json')","Path('data/metadata/E249_preregistration.json')").replace("experiment='E246'","experiment='E249'").replace('requests=4,trials=32','requests=16,trials=128').replace('old_first_loss_indices=[0,2]','broader_natural_groups_fixed=True').replace("registration_commit('E246'","registration_commit('E249'").replace('Register bounded supplied-length hidden-key diagnosis with unchanged starts','Register fixed broader supplied-length hidden-key recovery')
p=Path('tools/register_E249_broader_supplied_length_key.py');assert not p.exists();p.write_text(reg,encoding='utf-8')
print(dict(status='new_sources_prepared',no_experimental_outputs=True))
