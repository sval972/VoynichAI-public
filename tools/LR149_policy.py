import re
from urllib.parse import urlsplit
from tools.LR144_policy import tool_text,span,stop as old_stop
URL='https://folgerpedia.folger.edu/Technologies_of_Writing_in_the_Age_of_Print'
ARGS=dict(open=[dict(ref_id=URL)],response_length='long')
def plan(a):
 if a!=ARGS:raise ValueError('one literal Folger open only')
 return True
def stop(s):return old_stop(s) or 'access denied' in (s or '').casefold()
def public_uri(u):
 if type(u) is not str:return False
 m=re.fullmatch('cite([0-9]+)†([^†]+)†([^†]+)',u)
 if m:return ' '.join(m[2].casefold().split())=='luna digital image' and m[3] in ['luna.folger.edu','collections.folger.edu']
 if any(ord(c)<=32 or ord(c)==127 for c in u) or '\\' in u:return False
 try:
  p=urlsplit(u)
  return p.scheme=='https' and p.hostname in ['luna.folger.edu','collections.folger.edu'] and p.username is None and p.password is None and p.port in [None,443]
 except ValueError:return False
def gates(s,d):
 if stop(s) or d['shared_stop'] or not d['readable'] or d['explicit_wrong_identity']:p1='NOT_READY'
 elif d['partial_coverage'] or not(d['explicit_copy_identifier'] and d['Willis_title_author_1602']):p1='UNKNOWN'
 else:p1='INSTITUTIONAL_EXHIBITION_COPY_METADATA_ONLY'
 p2='SOURCE_PROVIDED_DIGITAL_COPY_LINK_ONLY' if p1=='INSTITUTIONAL_EXHIBITION_COPY_METADATA_ONLY' and d['copy_digital_context'] and public_uri(d['public_pointer_literal']) else 'NOT_READY_OR_UNKNOWN'
 return dict(P1=p1,P2=p2,P3='OPERATIVE_RULES_NOT_READY')
def check_observation(s,d):
 for k in ['shared_stop','readable','explicit_wrong_identity','partial_coverage','explicit_copy_identifier','Willis_title_author_1602','copy_digital_context','original_manuscript_or_rules_read']:assert type(d[k]) is bool
 assert d['shared_stop']==stop(s) and not d['original_manuscript_or_rules_read'] and type(d['anchors']) is list
 if not s:assert not d['anchors'] and not any(d[k] for k in ['readable','explicit_copy_identifier','Willis_title_author_1602','copy_digital_context'])
 else:assert d['anchors']
 for a in d['anchors']:assert span(s,a['literal'],a['start'])=={k:a[k] for k in ['start','end','literal']}
 identifiers=[a for a in d['anchors'] if a['role']=='IDENTIFIER'];descriptions=[a for a in d['anchors'] if a['role']=='COPY_DESCRIPTION']
 if d['explicit_copy_identifier']:assert any(re.search(r'\bSTC\s+25744a\b',a['literal']) for a in identifiers)
 if d['Willis_title_author_1602']:
  assert len(descriptions)==1
  t=descriptions[0]['literal'];assert 'stenograph' in t.casefold() and re.search(r'\bJohn\s+Willis\b|\bWillis,\s*John\b',t,re.I) and re.search(r'\b1602\b',t) and re.search(r'\bSTC\s+25744a\b',t)
 if d['copy_digital_context']:
  assert d['Willis_title_author_1602'] and public_uri(d['public_pointer_literal'])
  body=descriptions[0];ptr=[a for a in d['anchors'] if a['role']=='PUBLIC_POINTER' and a['literal']==d['public_pointer_literal']]
  context=[a for a in d['anchors'] if a['role']=='DIGITAL_CONTEXT'];assert len(ptr)==1 and context
  for a in ptr+context:assert body['start']<=a['start']<a['end']<=body['end']
  if d['public_pointer_literal'].startswith('cite'):
   ref=d['provided_source_reference'];assert type(ref) is str and re.fullmatch(r'turn[0-9]+view[0-9]+',ref) and 'cite'+ref+'' in s[:800]
 return gates(s,d)
