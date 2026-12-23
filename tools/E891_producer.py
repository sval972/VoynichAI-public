TYPES={'TypeError','AssertionError','ValueError','OSError','RuntimeError','ImportError','AttributeError','KeyError','MemoryError'}
STAGES={'FONT_IDENTITY','FIXED_FONT_AND_TRANSFORM','SYNTHETIC_PROBES_AND_HEADING_METRICS','FONT_POST_IDENTITY','METADATA'}
def interpret(producer,reference,reg):
 rows=[]
 for mode,doc in [('producer',producer),('reference',reference)]:
  assert doc['mode']==mode;v=doc['value'];d=v['diagnostic'];assert isinstance(d,dict) and d['type']in TYPES and d['stage']in STAGES and d['code']=='FIXED_FONT_OR_PREPROCESS_REFUSED' and d['raw_message_omitted']is True and v['probe']is None and v['no_weights_model_or_actual_control']is True and v['denied_audit_attempts']==[]
  identities=[]
  for label in ['font_before','font_after']:
   r=v[label]
   if r is not None:assert type(r)is dict and set(r)=={'bytes','SHA256'} and type(r['bytes'])is int and r['bytes']>=0 and type(r['SHA256'])is str and len(r['SHA256'])==64 and all(c in '0123456789abcdef' for c in r['SHA256'])
   identities.append(r)
  rows.append(dict(mode=mode,probe_absent=True,diagnostic={k:d[k] for k in ['type','stage','code','raw_message_omitted']},font_before=identities[0],font_after=identities[1],audit_denials=0,intermediate_synthetic_extent='UNKNOWN_NOT_RETURNED'))
 prediction=all(row['diagnostic']['stage']=='SYNTHETIC_PROBES_AND_HEADING_METRICS' and row['diagnostic']['type']==('TypeError'if row['mode']=='producer'else'AssertionError') and row['font_before']==reg['expected_font'] and row['font_after']is None for row in rows)
 return dict(ready=True,projection=dict(workers=rows,prediction_exact_stage_types=prediction,exact_failing_line_or_root_cause='UNESTABLISHED'),diagnostic=None)
