def assess(p,a):
 p=None if p is None or p['status']!='COMPLETE'else dict(window=p['source_text'],explicit_tool_or_service_error=False)
 names=['collection_identity','coordinate_convention','recording_omission']
 if not isinstance(a,dict) or sorted(a)!=sorted(['documentary_window_available','availability_reason','support','evidence']):raise ValueError('fields')
 if type(a['documentary_window_available'])is not bool or type(a['availability_reason'])is not str or not a['availability_reason']:raise ValueError('availability')
 if type(a['support'])is not dict or type(a['evidence'])is not dict or sorted(a['support'])!=sorted(names) or sorted(a['evidence'])!=sorted(names):raise ValueError('support keys')
 if not a['documentary_window_available']:
  if any(a['support'][n]is not None or a['evidence'][n]is not None for n in names):raise ValueError('unavailable evidence')
  result=None;label='NO_DOCUMENTARY_EVIDENCE_ASSESSED'
 else:
  if p is None or p['explicit_tool_or_service_error'] or type(p['window'])is not str:raise ValueError('no source window')
  flags=[];words=0
  for name in names:
   v=a['support'][name];e=a['evidence'][name]
   if type(v)is not bool:raise ValueError('support type')
   flags.append(v)
   if not v:
    if e is not None:raise ValueError('unsupported quote')
    continue
   if type(e)is not dict or sorted(e)!=['end','paraphrase','start']:raise ValueError('evidence fields')
   if type(e['start'])is not int or type(e['end'])is not int or e['start']<0 or e['start']>=e['end'] or e['end']>len(p['window']) or type(e['paraphrase'])is not str or not 1<=len(e['paraphrase'])<=600:raise ValueError('evidence bounds')
   words+=len(p['window'][e['start']:e['end']].split())
  if words>25:raise ValueError('quote bound')
  result=sum(flags)==3;label='EXPLICIT_COMPANION_ASSERTIONS_VISIBLE' if result else 'COMPANION_ASSERTIONS_NOT_ESTABLISHED_IN_VIEW'
 return dict(P1=label,prediction_pass=result,support=a['support'],source_assertions_only_not_verified_acquisition_or_calibration=True,one_semantic_observer_not_independent_human_replication=True)
