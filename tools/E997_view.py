import json
def project(a):
 p=a['projection'];value=dict(scope='E997',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],metadata=None if p is None else{k:p[k]for k in ['input_counts','macro_edges_by_key','macro_edges','pending_states','original_frozen_message_both_certificates_valid','distinguishable','shortest_witness_length','reference_accept','alternative_accept','complete_language_exhaustion','direct_positive_and_negative_membership_certified']},complete_numeric_macro_ledger_bytes_identical=a.get('complete_numeric_ledger_bytes_identical'),reused_constructed_control_only=True,no_native_input_or_new_key_search=True,computed_witness_not_independent_observation_or_heldout_accuracy=True);text=json.dumps(value,ensure_ascii=True,separators=(',',':'))
 if len(text)>4095:raise ValueError('4096ASCII view cap; no shortening fallback')
 return text+'\n'
