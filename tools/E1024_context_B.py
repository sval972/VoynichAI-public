import json
def validate(c):
 tests=[]
 def need(key,path,value):tests.append((key,path,value))
 for k in c:
  if k[:1]=='E' and not k.endswith('_assessment'):need(k,['P0'],'PASS_SCOPED_PROVENANCE');need(k,['all_owned_children_ended'],True)
 for k in ['E1011_outcome','E1012_outcome','E1013']:need(k,['prediction_pass'],True);need(k,['secondary_prediction_pass'],True)
 need('E1013',['complete_ledgers_identical'],True);need('E1013',['projection','optima',0,'mask'],0);need('E1013',['projection','optima',0,'choices'],[[4,0]])
 need('E1014',['prediction_pass'],False)
 for name,value in [('role','EXTERNAL_CONTROL_FROZEN_MODEL_REPLICATION_DEVELOPMENT'),('payload_read_permission','CLOSED'),('disjoint_from_old8',True),('later_model_predictions_not_executed',True)]:need('E1015',['projection',name],value)
 for name in ['all_full_member_files_identical','native_terminal_output_files_intact']:need('E1016',[name],True)
 for name in ['pixel_decodes','document_or_grammar_parses','geometry_or_scores']:need('E1016',['projection',name],0)
 for name in ['prediction_pass','secondary_prediction_pass','complete_score_group_ledgers_identical']:need('E1017',[name],None)
 for name in ['complete_format_ledgers_identical','all_required_sample_planes_identical']:need('E1017',[name],True)
 for name,value in [('all_formats_ready',True),('mapping_status','UNSUPPORTED'),('mapping_error','zero_axis')]:need('E1017',['projection',name],value)
 for name in ['positive_margins','nonpositive_margins','positive_recorded','nonpositive_recorded','minimum_margin','minimum_recorded','score_cells']:need('E1017',['projection',name],None)
 for name in ['prediction_pass','secondary_prediction_pass','complete_domain_ledgers_identical','no_scores_or_E1017_repair']:need('E1018',[name],True)
 need('E1019',['prediction_pass'],False);need('E1019',['secondary_prediction_pass'],True);need('E1019',['no_source_reads_or_E1017_repair'],True)
 for name in ['common_collapsed_input','all_exact_analytic_identities']:need('E1019',['projection',name],True)
 for scope in ['E1020','E1021','E1022','E1023']:need(scope+'_outcome',['prediction_pass'],None)
 for scope in ['E1021','E1022','E1023']:
  key=scope+'_assessment';need(key,['documentary_window_available'],False)
  for typ in ['support','evidence']:
   for name in c[key][typ]:need(key,[typ,name],None)
 for name,value in [('additional_postseal_human_source_hunk_display',True),('additional_display_status','TRUNCATED'),('exact_original_additional_tool_return_retained',False),('exact_additional_visible_or_omitted_scalar_count','UNKNOWN_NOT_RECORDED'),('no_source_bytes_trimmed_or_changed',True)]:need('extra_exposure',[name],value)
 need('absence',['original_scientific_predictions'],[None,None]);need('absence',['original_mapping_error'],'zero_axis')
 for key,path,expected in tests:
  actual=c[key]
  for part in path:actual=actual[part]
  if json.dumps(actual,sort_keys=True,separators=(',',':'),allow_nan=False)!=json.dumps(expected,sort_keys=True,separators=(',',':'),allow_nan=False):raise ValueError('context '+key+' '+str(path))
 return True
