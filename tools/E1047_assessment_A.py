NAMES=['collection_identity','coordinate_convention','recording_omission']
def assess(projection,a):
 if type(a)is not dict or set(a)!={'documentary_window_available','availability_reason','support','evidence'}or type(a['documentary_window_available'])is not bool or type(a['availability_reason'])is not str or not a['availability_reason']or type(a['support'])is not dict or type(a['evidence'])is not dict or set(a['support'])!=set(NAMES)or set(a['evidence'])!=set(NAMES):raise ValueError('assessment frame')
 available=a['documentary_window_available'];p=None if projection is None or projection['status']!='COMPLETE'else dict(window=projection['source_text'],explicit_tool_or_service_error=False)
 if available:
  if p is None or p['explicit_tool_or_service_error']or type(p['window'])is not str:raise ValueError('no admitted documentary window')
  words=0
  for name in NAMES:
   v=a['support'][name];e=a['evidence'][name]
   if type(v)is not bool:raise ValueError('strict support flag')
   if v:
    if type(e)is not dict or set(e)!={'start','end','paraphrase'}or type(e['start'])is not int or type(e['end'])is not int or not 0<=e['start']<e['end']<=len(p['window'])or type(e['paraphrase'])is not str or not 1<=len(e['paraphrase'])<=600:raise ValueError('evidence span/paraphrase')
    words+=len(p['window'][e['start']:e['end']].split())
   elif e is not None:raise ValueError('unsupported has no invented quote')
  if words>25:raise ValueError('total source quote cap')
  primary=all(a['support'].values());P1='EXPLICIT_COMPANION_ASSERTIONS_VISIBLE'if primary else'COMPANION_ASSERTIONS_NOT_ESTABLISHED_IN_VIEW'
 else:
  if any(a['support'][n]is not None or a['evidence'][n]is not None for n in NAMES):raise ValueError('unavailable flags remain null')
  primary=None;P1='NO_DOCUMENTARY_EVIDENCE_ASSESSED'
 return dict(P1=P1,prediction_pass=primary,support=a['support'],source_assertions_only_not_verified_acquisition_or_calibration=True,one_semantic_observer_not_independent_human_replication=True)
