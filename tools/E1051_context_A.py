from tools.E1044_context_A import validate as prior
def validate(c):
 prior(c)
 for n,expected in [(1045,False),(1046,True),(1047,None),(1048,True),(1049,True),(1050,True)]:
  a=c['E'+str(n)+'_outcome'];assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']is True and a['prediction_pass']is expected
 a=c['E1045'];assert a['prediction_pass']is False and a['secondary_prediction_pass']is True and a['inputs_identity_after']is True and a['projection']['provided_label_development_not_physical_or_native']is True
 a=c['E1046'];assert a['prediction_pass']is True and a['secondary_prediction_pass']is True and a['oracle_fit_not_predictive_accuracy']is True and a['projection']['oracle_fit_not_predictive_accuracy']is True and a['physical_or_native_reference_admission']is False
 a=c['E1047'];p=a['projection'];assert a['prediction_pass']is None and a['semantic_observers']==0 and type(a['semantic_observers'])is int and p['status']=='REFUSED_RECORD_EXAMPLE'and p['record_example_detected']is True
 for k in ['source_scalars','quoted_bytes','quoted_SHA256','source_text','quoted_ascii']:assert p[k]is None
 d=c['E1047_assessment'];assert d['documentary_window_available']is False and set(d['support'])==set(d['evidence'])=={'collection_identity','coordinate_convention','recording_omission'}and all(v is None for v in d['support'].values())and all(v is None for v in d['evidence'].values())
 for scope in ['E1048','E1049','E1050']:
  a=c[scope];assert a['prediction_pass']is True and a['secondary_prediction_pass']is True and a['inputs_identity_after']is True and a['physical_or_native_reference_admission']is False and a['projection']['physical_or_native_reference_admission']is False
 assert c['E1048']['projection']['provided_identities_only']is True
 assert c['E1049']['projection']['adaptive_descriptive_not_causal_or_predictive']is True
 assert c['E1050']['projection']['serialization_not_acquisition_time']is True and c['E1050']['projection']['adaptive_design_algebra_not_causal']is True
 n=c['output_clarification'];assert n['status']=='PROSPECTIVE_BEFORE_QUALIFICATION_AND_SOURCE'and n['originals_preserved']is True and type(n['qualified_runs'])is int and n['qualified_runs']==0 and type(n['source_decompositions'])is int and n['source_decompositions']==0
 n=c['proof_retention'];assert n['qualification_binding_unchanged']is True and n['omitted_from_release_and_closure_stage']is True and n['retained_in_working_tree_during_actual']is True and n['committed_after_actual_without_backdating']is True and n['original_freeze_and_result_and_seal_unchanged']is True
 n=c['freeze_preservation'];assert n['original_config_retained_not_overwritten']is True and n['original_missing_freeze_remains_absent']is True and n['original_missing_freeze']=='data/metadata/E1046_code_freeze.json'and n['active_freeze']=='data/metadata/E1046_code_freeze_v2.json'
 return True
