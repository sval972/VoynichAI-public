from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
a=read('results/E998/v1/independent_audit.json');p=a['projection'];old=read('results/E997/v1/independent_audit.json')['projection']
assert a['prediction_pass']is True and a['complete_numeric_ledger_bytes_identical']is True and p['reference_only']is True and p['shortest_witness_length']==2 and p['reference_accept']is True and p['alternative_accept']is False and p['complete_inclusion_exhaustion']is False and p['relation']=='INCOMPARABLE'and p['direct_positive_and_negative_membership_certified']is True
assert old['reference_accept']is False and old['alternative_accept']is True and old['shortest_witness_length']==1 and p['original_frozen_message_both_certificates_valid']is True and p['input_counts']['labels']==17 and p['input_counts']['original_ciphertext']==41
assert p['input_counts']['macro_rows']==9602 and p['macro_edges_by_key']==[5664,3938]and p['pending_states']==48
q=read('results/E998/v1/math_qualification.json');assert q['owned_models']==260 and q['bounded_message_memberships']==17620 and q['explicit_state_move_time_censors']==6 and q['qualification_edition']==2
c=read('logs/resume_20261019_checkpoint_214.json');assert c['closed_scopes']==298 and c['total_original_P0_partial_scopes']==27 and c['fresh_reused_native_TRAIN_text_analysis_scopes']==[]and c['fresh_no_native_transcription_body_or_fitted_statistics']is True and c['historical_reused_native_TRAIN_text_analysis_scopes']==['E996']
write('data/metadata/E998_interpretation_check.json',dict(utc=now(),status='PASS',bindings={path:sha(path)for path in ['results/E998/v1/independent_audit.json','results/E997/v1/independent_audit.json','reports/E998_PREDICTIVE_LIMITS_ADDENDUM.md','logs/resume_20261019_checkpoint_214.json']},no_shorter_reference_only_message_is_minimality_corollary_not_new_scan=True,computed_examples_not_independent_observations=True,no_accuracy_or_unique_key_inference=True));print('E998 directional/minimality arithmetic and protected-role/checkpoint interpretation verified.')
