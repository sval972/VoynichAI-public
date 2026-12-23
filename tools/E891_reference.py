def interpret(first,second,reg):
 accepted=('TypeError','AssertionError','ValueError','OSError','RuntimeError','ImportError','AttributeError','KeyError','MemoryError');stages=('FONT_IDENTITY','FIXED_FONT_AND_TRANSFORM','SYNTHETIC_PROBES_AND_HEADING_METRICS','FONT_POST_IDENTITY','METADATA');output=[]
 for i,data in enumerate([first,second]):
  role=['producer','reference'][i]
  if data['mode']!=role:raise ValueError('ROLE')
  value=data['value'];error=value['diagnostic']
  if type(error)is not dict or error['type']not in accepted or type(error['stage'])is not str or error['stage']not in stages or error['code']!='FIXED_FONT_OR_PREPROCESS_REFUSED' or error['raw_message_omitted']is not True or value['probe']is not None or value['no_weights_model_or_actual_control']is not True or value['denied_audit_attempts']!=[]:raise ValueError('BOUNDED_REFUSAL')
  for field in ('font_before','font_after'):
   item=value[field]
   if item is None:continue
   if not(type(item)is dict and sorted(item)==['SHA256','bytes'] and type(item['bytes'])is int and item['bytes']>=0 and type(item['SHA256'])is str and len(item['SHA256'])==64 and all(c in '0123456789abcdef' for c in item['SHA256'])):raise ValueError('IDENTITY')
  output.append({'mode':role,'probe_absent':True,'diagnostic':{'type':error['type'],'stage':error['stage'],'code':error['code'],'raw_message_omitted':True},'font_before':value['font_before'],'font_after':value['font_after'],'audit_denials':0,'intermediate_synthetic_extent':'UNKNOWN_NOT_RETURNED'})
 expected=True
 for index,row in enumerate(output):expected=expected and row['diagnostic']['type']==['TypeError','AssertionError'][index] and row['diagnostic']['stage']=='SYNTHETIC_PROBES_AND_HEADING_METRICS' and row['font_before']==reg['expected_font'] and row['font_after']is None
 return {'ready':True,'projection':{'workers':output,'prediction_exact_stage_types':bool(expected),'exact_failing_line_or_root_cause':'UNESTABLISHED'},'diagnostic':None}
