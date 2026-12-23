import json

def validate(c):
 tests=[]
 def need(key,path,value):tests.append((key,path,value))
 for n,value in enumerate([False,False,True,False,None,True,True,None,False,False,True,True,True,True,True,True,None,True,None],1025):
  key='E'+str(n)+'_outcome';need(key,['P0'],'PASS_SCOPED_PROVENANCE');need(key,['all_owned_children_ended'],True);need(key,['prediction_pass'],value)
 for scope in ['E1027','E1037','E1038','E1039','E1040','E1042']:need(scope,['prediction_pass'],True)
 need('E1028',['prediction_pass'],False);need('E1028',['secondary_prediction_pass'],False)
 for scope in ['E1029','E1041','E1043']:
  key=scope+'_assessment';need(key,['documentary_window_available'],False)
  for typ in ['support','evidence']:
   for name in c[key][typ]:need(key,[typ,name],None)
 for key,value in [('positional_point_channels',True),('pen_contact_boundary_semantics',False),('explicit_file_format',True)]:need('E1034_assessment',['support',key],value)
 for scope,value in [('E1030',True),('E1025',False)]:
  for name in c[scope+'_assessment']['support']:need(scope+'_assessment',['support',name],value)
 need('E1037',['projection','text_or_record_parses'],0)
 for key in ['test_character_or_body_decodes','coordinate_or_schema_parses']:need('E1038',['projection',key],0)
 for key in c['E1038']['projection']['conditions']:need('E1038',['projection','conditions',key],True)
 for scope in ['E1040','E1042']:
  for key,value in [('physical_or_native_reference_admission',False),('inputs_identity_after',True),('secondary_prediction_pass',True)]:need(scope,[key],value)
 for key,value in [('status','VERIFIED_MODEL_GENERATED_ALTERNATIVE'),('generated_model_only',True),('not_observed_history',True)]:need('E1042',['projection','construction',key],value)
 for path,value in [(['projection'],None),(['prediction_pass'],None),(['frame','checks','representation_cap'],False),(['frame','failed_checks'],['representation_cap']),(['frame','prediction_pass'],True)]:need('E1043',path,value)
 for scope in ['E1026','E1032']:
  for key,value in [('entity_read_calls',0),('entity_retained_bytes',0),('no_body_backfill_permitted',True)]:need('no_body_'+scope,[key],value)
 need('absence',['original_scientific_predictions'],[None,None]);need('absence',['original_mapping_error'],'zero_axis')
 for key,value in [('additional_display_status','TRUNCATED'),('exact_original_additional_tool_return_retained',False),('exact_additional_visible_or_omitted_scalar_count','UNKNOWN_NOT_RECORDED')]:need('extra_exposure',[key],value)
 for key,path,expected in tests:
  actual=c[key]
  for part in path:actual=actual[part]
  if json.dumps(actual,sort_keys=True,separators=(',',':'),allow_nan=False)!=json.dumps(expected,sort_keys=True,separators=(',',':'),allow_nan=False):raise ValueError('context '+key+' '+str(path))
 return True
