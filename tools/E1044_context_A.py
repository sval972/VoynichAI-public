def validate(c):
 expected=[False,False,True,False,None,True,True,None,False,False,True,True,True,True,True,True,None,True,None]
 for n,value in zip(range(1025,1044),expected):
  a=c['E'+str(n)+'_outcome'];assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']is True and a['prediction_pass']is value
 for scope in ['E1027','E1037','E1038','E1039','E1040','E1042']:assert c[scope]['prediction_pass']is True
 assert c['E1028']['prediction_pass']is False and c['E1028']['secondary_prediction_pass']is False
 for scope in ['E1029','E1041','E1043']:
  a=c[scope+'_assessment'];assert a['documentary_window_available']is False and all(v is None for v in a['support'].values())and all(v is None for v in a['evidence'].values())
 s=c['E1034_assessment']['support'];assert s==dict(positional_point_channels=True,pen_contact_boundary_semantics=False,explicit_file_format=True)and all(type(v)is bool for v in s.values())
 assert all(v is True for v in c['E1030_assessment']['support'].values())and all(v is False for v in c['E1025_assessment']['support'].values())
 assert c['E1037']['projection']['text_or_record_parses']==0 and type(c['E1037']['projection']['text_or_record_parses'])is int
 p=c['E1038']['projection'];assert p['test_character_or_body_decodes']==0 and type(p['test_character_or_body_decodes'])is int and p['coordinate_or_schema_parses']==0 and type(p['coordinate_or_schema_parses'])is int and all(v is True for v in p['conditions'].values())
 for scope in ['E1040','E1042']:assert c[scope]['physical_or_native_reference_admission']is False and c[scope]['inputs_identity_after']is True and c[scope]['secondary_prediction_pass']is True
 p=c['E1042']['projection']['construction'];assert p['status']=='VERIFIED_MODEL_GENERATED_ALTERNATIVE'and p['generated_model_only']is True and p['not_observed_history']is True
 a=c['E1043'];assert a['projection']is None and a['prediction_pass']is None and a['frame']['checks']['representation_cap']is False and a['frame']['failed_checks']==['representation_cap']and a['frame']['prediction_pass']is True
 for scope in ['E1026','E1032']:
  n=c['no_body_'+scope];assert n['entity_read_calls']==0 and type(n['entity_read_calls'])is int and n['entity_retained_bytes']==0 and type(n['entity_retained_bytes'])is int and n['no_body_backfill_permitted']is True
 assert c['absence']['original_scientific_predictions']==[None,None]and c['absence']['original_mapping_error']=='zero_axis'
 n=c['extra_exposure'];assert n['additional_display_status']=='TRUNCATED'and n['exact_original_additional_tool_return_retained']is False and n['exact_additional_visible_or_omitted_scalar_count']=='UNKNOWN_NOT_RECORDED'
 return True
