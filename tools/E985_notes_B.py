import hashlib
def check(text,value):
 verdicts=['source_record_correspondence_visible','editorial_transformations_explicit','physical_abbreviation_links_documented'];mapping=['CORRESPONDENCE','TRANSFORM','PHYSICAL']
 fields=['CORRESPONDENCE','TRANSFORM','PHYSICAL','LICENSE','UNCERTAINTY']
 keys=['source_SHA256','claims','observations','inferences','unknowns','public_native_example_or_membership_unclear']+verdicts
 if type(text)!=str or len(text)>4096 or type(value)!=dict or sorted(value)!=sorted(keys)or value['source_SHA256']!=hashlib.sha256(text.encode('utf8')).hexdigest()or type(value['claims'])!=list or len(value['claims'])>8 or type(value['public_native_example_or_membership_unclear'])!=bool:raise ValueError('root')
 for k in ('observations','inferences','unknowns'):
  if type(value[k])!=list or len(value[k])>16:raise ValueError('notes')
  for n in value[k]:
   if type(n)!=str or len(n)<1 or len(n)>2000 or any(55296<=ord(c)<=57343 for c in n):raise ValueError('note item')
 qualified=[];seen=[];total=0
 for c in value['claims']:
  if type(c)!=dict or sorted(c)!=['confidence','end','field','interpretation','literal','start']or c['field']not in fields or c['confidence']not in ('HIGH','MEDIUM','LOW'):raise ValueError('claim schema')
  lo=c['start'];hi=c['end'];q=c['literal']
  if type(lo)!=int or type(hi)!=int or lo<0 or hi<=lo or hi>len(text)or type(q)!=str or len(q)<1 or len(q)>240 or hi-lo!=len(q):raise ValueError('positions')
  for j,char in enumerate(q):
   if text[lo+j]!=char:raise ValueError('literal')
  n=c['interpretation']
  if type(n)!=str or len(n)<1 or len(n)>2000 or any(55296<=ord(char)<=57343 for char in n):raise ValueError('interpretation')
  identity=(c['field'],lo,hi)
  if identity in seen:raise ValueError('duplicate')
  seen.append(identity);inside=False
  for char in q:
   if char.isspace():inside=False
   elif not inside:total+=1;inside=True
  if c['confidence']=='HIGH':qualified.append(c['field'])
 if total>25:raise ValueError('wordcap')
 for i,key in enumerate(verdicts):
  v=value[key]
  if v is not None and type(v)!=bool:raise ValueError('verdict')
  if v is True and mapping[i]not in qualified:raise ValueError('support')
  if v is None and len(value['unknowns'])==0:raise ValueError('unexplained unknown')
 return dict(source_SHA256=value['source_SHA256'],claim_count=len(value['claims']),quoted_words=total,manual_source_support_verdicts={key:value[key]for key in verdicts},public_native_quarantine=value['public_native_example_or_membership_unclear'],human_interpretation_not_independently_certified=True,no_native_admission=True)
