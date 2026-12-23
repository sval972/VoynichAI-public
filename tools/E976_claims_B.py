import hashlib,string
def h(x):return type(x)==str and len(x)==64 and all(c in string.hexdigits[:16]for c in x)
def words(s):
 n=0;inside=False
 for c in s:
  if c.isspace():inside=False
  elif not inside:n+=1;inside=True
 return n
def check(ledger,frames):
 if type(ledger)!=dict or sorted(ledger)!=['reading_return_SHA256','roles']or not h(ledger['reading_return_SHA256'])or type(ledger['roles'])!=dict or sorted(ledger['roles'])!=['A','B']or type(frames)!=dict or sorted(frames)!=['A','B']:raise ValueError('ledger')
 names=['PRIMARY_IDENTITY','PRODUCTION_PROTOCOL','INPUT_CONTRACT','ARTIFACT_LOCATOR','INDEPENDENT_CONTROL','SEMANTIC_EVIDENCE','UNCERTAINTY','OTHER'];out=[];total=0
 for role in ('A','B'):
  f=frames[role];v=ledger['roles'][role]
  if type(f)!=dict or type(f.get('window'))!=str or len(f['window'])>16000 or f.get('role')!=role:raise ValueError('frame')
  text=f['window'];sha=hashlib.sha256(text.encode()).hexdigest()
  if f.get('window_UTF8_SHA256')!=sha:raise ValueError('hash')
  if type(v)!=dict or sorted(v)!=['assessable','claims','inferences','observations','public_native_text_example_observed','role','source_window_SHA256','unknowns']or v['role']!=role or v['source_window_SHA256']!=sha or type(v['assessable'])!=bool or type(v['public_native_text_example_observed'])!=bool or type(v['claims'])!=list or len(v['claims'])>16:raise ValueError('record')
  if v['assessable']and f.get('record_identity_literals_pass')is not True:raise ValueError('identity')
  for name in ['observations','inferences','unknowns']:
   if type(v[name])!=list or len(v[name])>16:raise ValueError('notes')
   for note in v[name]:
    if type(note)!=str or len(note)not in range(1,2001)or any(55296<=ord(c)<=57343 for c in note):raise ValueError('note')
  if not v['assessable']and not v['unknowns']:raise ValueError('reason')
  qualified={name:[]for name in sorted(names)};n=0;seen=[]
  for i,c in enumerate(v['claims']):
   if type(c)!=dict or sorted(c)!=['confidence','end','field','interpretation','literal','scope','start']or c['field']not in names or c['scope']not in ['CURRENT_METHOD','OTHER_RESOURCE','GENERAL','UNRESOLVED']or c['confidence']not in ['HIGH','MEDIUM','LOW']:raise ValueError('fields')
   lo,hi=c['start'],c['end'];q=c['literal']
   if type(lo)!=int or type(hi)!=int or lo<0 or hi<=lo or hi>len(text)or type(q)!=str or len(q)not in range(1,241)or hi-lo!=len(q):raise ValueError('span')
   for j,ch in enumerate(q):
    if text[lo+j]!=ch:raise ValueError('literal')
   if type(c['interpretation'])!=str or len(c['interpretation'])not in range(1,2001)or any(55296<=ord(x)<=57343 for x in c['interpretation']):raise ValueError('interpretation')
   key=c['field'],c['scope'],lo,hi
   if key in seen:raise ValueError('duplicate')
   seen.append(key);n+=words(q)
   if c['scope']=='CURRENT_METHOD'and c['confidence']=='HIGH':qualified[c['field']].append(i)
  total+=n;primary=secondary=meaning=None
  if v['assessable']:
   primary=bool(qualified['PRIMARY_IDENTITY'])and bool(qualified['PRODUCTION_PROTOCOL'])and bool(qualified['INPUT_CONTRACT']);secondary=bool(qualified['PRIMARY_IDENTITY'])and bool(qualified['ARTIFACT_LOCATOR'])and bool(qualified['INDEPENDENT_CONTROL']);meaning=primary and secondary and bool(qualified['SEMANTIC_EVIDENCE'])
  out.append(dict(role=role,assessable=v['assessable'],qualifying_indices=qualified,literal_words=n,prediction_pass=primary,secondary_control_prediction_pass=secondary,semantic_documentary_gate=meaning,public_native_text_example_observed=v['public_native_text_example_observed']))
 if total>25:raise ValueError('quote count')
 if frames['A']['window']!=frames['B']['window']or frames['A']['window_UTF8_SHA256']!=frames['B']['window_UTF8_SHA256']:raise ValueError('same window')
 agree=True
 for name in ['assessable','prediction_pass','secondary_control_prediction_pass','semantic_documentary_gate']:
  if out[0][name]!=out[1][name]:agree=False
 quarantine=out[0]['public_native_text_example_observed']or out[1]['public_native_text_example_observed'];primary=out[0]['prediction_pass']if agree and not quarantine else None;secondary=out[0]['secondary_control_prediction_pass']if agree and not quarantine else None;meaning=out[0]['semantic_documentary_gate']if agree and not quarantine else None
 tag='QUARANTINED_PUBLIC_NATIVE_TEXT'if quarantine else'CLAIM_GATE_DISAGREEMENT'if not agree else'UNASSESSED_SOURCE_IDENTITY_OR_CONTEXT'if primary is None else'HUMAN_SAMPLE_PROTOCOL_DOCUMENTED_ONLY'if primary else'HUMAN_SAMPLE_PROTOCOL_NOT_ESTABLISHED'
 return dict(role_results=out,global_literal_words=total,role_verdict_agreement=agree,public_native_text_quarantine=quarantine,prediction_pass=primary,secondary_control_prediction_pass=secondary,semantic_documentary_gate=meaning,readiness_conjunction=None if primary is None or secondary is None else primary and secondary,P0='NOT_READY_TECHNICAL_GATE'if not agree and not quarantine else'PASS_SCOPED_PROVENANCE',P1=tag,human_semantics_not_independently_certified=True,no_generator_run_native_or_decoder_admission=True)
