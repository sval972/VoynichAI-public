import hashlib
FIELDS={'CORRESPONDENCE','TRANSFORM','PHYSICAL','LICENSE','UNCERTAINTY'}
VERDICTS={'source_record_correspondence_visible':'CORRESPONDENCE','editorial_transformations_explicit':'TRANSFORM','physical_abbreviation_links_documented':'PHYSICAL'}
def check(text,d):
 keys={'source_SHA256','claims','observations','inferences','unknowns','public_native_example_or_membership_unclear',*VERDICTS}
 if type(text)is not str or len(text)>4096 or type(d)is not dict or set(d)!=keys or d['source_SHA256']!=hashlib.sha256(text.encode()).hexdigest()or type(d['claims'])is not list or len(d['claims'])>8 or type(d['public_native_example_or_membership_unclear'])is not bool:raise ValueError('notes root')
 for key in ['observations','inferences','unknowns']:
  if type(d[key])is not list or len(d[key])>16 or any(type(n)is not str or not 1<=len(n)<=2000 or any(0xd800<=ord(c)<=0xdfff for c in n)for n in d[key]):raise ValueError('notes')
 qualified=set();words=0;seen=set()
 for c in d['claims']:
  if type(c)is not dict or set(c)!={'field','literal','start','end','interpretation','confidence'}or c['field']not in FIELDS or c['confidence']not in ['HIGH','MEDIUM','LOW']:raise ValueError('claim')
  lo,hi=c['start'],c['end'];q=c['literal']
  if type(lo)is not int or type(hi)is not int or not 0<=lo<hi<=len(text)or type(q)is not str or not 1<=len(q)<=240 or text[lo:hi]!=q:raise ValueError('span')
  if type(c['interpretation'])is not str or not 1<=len(c['interpretation'])<=2000 or any(0xd800<=ord(ch)<=0xdfff for ch in c['interpretation']):raise ValueError('interpretation')
  k=c['field'],lo,hi
  if k in seen:raise ValueError('duplicate claim')
  seen.add(k);words+=len(q.split())
  if c['confidence']=='HIGH':qualified.add(c['field'])
 if words>25:raise ValueError('quote cap')
 for key,field in VERDICTS.items():
  if d[key]is not None and type(d[key])is not bool:raise ValueError('verdict type')
  if d[key]is True and field not in qualified:raise ValueError('unattributed positive verdict')
  if d[key]is None and not d['unknowns']:raise ValueError('unknown reason')
 return dict(source_SHA256=d['source_SHA256'],claim_count=len(d['claims']),quoted_words=words,manual_source_support_verdicts={k:d[k]for k in VERDICTS},public_native_quarantine=d['public_native_example_or_membership_unclear'],human_interpretation_not_independently_certified=True,no_native_admission=True)
