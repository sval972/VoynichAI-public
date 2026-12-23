import json
from tools.E1044_context_B import validate as prior
def validate(c):
 prior(c);checks=[]
 def need(key,path,value):checks.append((key,path,value))
 for n,value in [(1045,False),(1046,True),(1047,None),(1048,True),(1049,True),(1050,True)]:
  key='E'+str(n)+'_outcome'
  for path,v in [(['P0'],'PASS_SCOPED_PROVENANCE'),(['all_owned_children_ended'],True),(['prediction_pass'],value)]:need(key,path,v)
 for path,value in [(['prediction_pass'],False),(['secondary_prediction_pass'],True),(['inputs_identity_after'],True),(['projection','provided_label_development_not_physical_or_native'],True)]:need('E1045',path,value)
 for path,value in [(['prediction_pass'],True),(['secondary_prediction_pass'],True),(['oracle_fit_not_predictive_accuracy'],True),(['projection','oracle_fit_not_predictive_accuracy'],True),(['physical_or_native_reference_admission'],False)]:need('E1046',path,value)
 for path,value in [(['prediction_pass'],None),(['semantic_observers'],0),(['projection','status'],'REFUSED_RECORD_EXAMPLE'),(['projection','record_example_detected'],True)]:need('E1047',path,value)
 for k in ['source_scalars','quoted_bytes','quoted_SHA256','source_text','quoted_ascii']:need('E1047',['projection',k],None)
 names=['collection_identity','coordinate_convention','recording_omission'];assert sorted(c['E1047_assessment']['support'])==sorted(names)and sorted(c['E1047_assessment']['evidence'])==sorted(names);need('E1047_assessment',['documentary_window_available'],False)
 for field in ['support','evidence']:
  for name in names:need('E1047_assessment',[field,name],None)
 for scope in ['E1048','E1049','E1050']:
  for path,value in [(['prediction_pass'],True),(['secondary_prediction_pass'],True),(['inputs_identity_after'],True),(['physical_or_native_reference_admission'],False),(['projection','physical_or_native_reference_admission'],False)]:need(scope,path,value)
 need('E1048',['projection','provided_identities_only'],True);need('E1049',['projection','adaptive_descriptive_not_causal_or_predictive'],True)
 for k in ['serialization_not_acquisition_time','adaptive_design_algebra_not_causal']:need('E1050',['projection',k],True)
 for path,value in [(['status'],'PROSPECTIVE_BEFORE_QUALIFICATION_AND_SOURCE'),(['originals_preserved'],True),(['qualified_runs'],0),(['source_decompositions'],0)]:need('output_clarification',path,value)
 for k in ['qualification_binding_unchanged','omitted_from_release_and_closure_stage','retained_in_working_tree_during_actual','committed_after_actual_without_backdating','original_freeze_and_result_and_seal_unchanged']:need('proof_retention',[k],True)
 for path,value in [(['original_config_retained_not_overwritten'],True),(['original_missing_freeze_remains_absent'],True),(['original_missing_freeze'],'data/metadata/E1046_code_freeze.json'),(['active_freeze'],'data/metadata/E1046_code_freeze_v2.json')]:need('freeze_preservation',path,value)
 for key,path,expected in checks:
  actual=c[key]
  for part in path:actual=actual[part]
  if json.dumps(actual,sort_keys=True,separators=(',',':'),allow_nan=False)!=json.dumps(expected,sort_keys=True,separators=(',',':'),allow_nan=False):raise ValueError('context '+key+' '+str(path))
 return True
