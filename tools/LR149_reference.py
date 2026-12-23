import re
from urllib.parse import urlparse
from tools.LR144_reference import text,anchor,blocked as old_blocked
def plan(a):
 if a!={'open':[{'ref_id':'https://folgerpedia.folger.edu/Technologies_of_Writing_in_the_Age_of_Print'}],'response_length':'long'}:raise ValueError('fixed Folger metadata request')
 return True
def blocked(s):return old_blocked(s) or (isinstance(s,str) and s.lower().find('access denied')>=0)
def pointer(u):
 if not isinstance(u,str):return False
 if u.startswith('cite') and u.endswith(''):
  parts=u[len('cite'):-len('')].split('†')
  return len(parts)==3 and parts[0].isascii() and parts[0].isdecimal() and parts[0]!='' and parts[1].lower().split()==['luna','digital','image'] and parts[2] in ('luna.folger.edu','collections.folger.edu')
 if chr(92) in u or any(ord(c)<33 or ord(c)==127 for c in u):return False
 try:p=urlparse(u);port=p.port
 except ValueError:return False
 return p.scheme=='https' and p.hostname in ('luna.folger.edu','collections.folger.edu') and p.username is None and p.password is None and port in (None,443)
def gates(s,d):
 p1='INSTITUTIONAL_EXHIBITION_COPY_METADATA_ONLY'
 if blocked(s) or d['shared_stop'] or not d['readable'] or d['explicit_wrong_identity']:p1='NOT_READY'
 elif d['partial_coverage'] or not d['explicit_copy_identifier'] or not d['Willis_title_author_1602']:p1='UNKNOWN'
 p2='NOT_READY_OR_UNKNOWN'
 if p1=='INSTITUTIONAL_EXHIBITION_COPY_METADATA_ONLY' and d['copy_digital_context'] and pointer(d['public_pointer_literal']):p2='SOURCE_PROVIDED_DIGITAL_COPY_LINK_ONLY'
 return {'P1':p1,'P2':p2,'P3':'OPERATIVE_RULES_NOT_READY'}
def observation(s,d):
 for k in ('shared_stop','readable','explicit_wrong_identity','partial_coverage','explicit_copy_identifier','Willis_title_author_1602','copy_digital_context','original_manuscript_or_rules_read'):assert type(d[k])==bool
 assert d['shared_stop']==blocked(s) and d['original_manuscript_or_rules_read'] is False and isinstance(d['anchors'],list)
 if s is None or s=='':assert len(d['anchors'])==0 and not any(d[k] for k in ('readable','explicit_copy_identifier','Willis_title_author_1602','copy_digital_context'))
 else:assert len(d['anchors'])>0
 byrole={}
 for a in d['anchors']:
  assert anchor(s,a['literal'],a['start'])=={k:a[k] for k in ('start','end','literal')};byrole.setdefault(a['role'],[]).append(a)
 if d['explicit_copy_identifier']:assert any(re.search(r'\bSTC\s+25744a\b',a['literal']) for a in byrole.get('IDENTIFIER',[]))
 if d['Willis_title_author_1602']:
  assert len(byrole.get('COPY_DESCRIPTION',[]))==1
  b=byrole['COPY_DESCRIPTION'][0];t=b['literal'].lower()
  assert 'stenograph' in t and re.search(r'\bjohn\s+willis\b|\bwillis,\s*john\b',t) and re.search(r'\b1602\b',t) and re.search(r'\bstc\s+25744a\b',t)
 if d['copy_digital_context']:
  assert d['Willis_title_author_1602'] and pointer(d['public_pointer_literal'])
  b=byrole['COPY_DESCRIPTION'][0];points=[a for a in byrole.get('PUBLIC_POINTER',[]) if a['literal']==d['public_pointer_literal']];ctx=byrole.get('DIGITAL_CONTEXT',[])
  assert len(points)==1 and len(ctx)>0
  for a in points+ctx:assert a['start']>=b['start'] and a['end']<=b['end']
  if d['public_pointer_literal'].startswith('cite'):
   r=d['provided_source_reference'];assert isinstance(r,str) and re.fullmatch('turn[0-9]+view[0-9]+',r) and s[:800].find('cite'+r+'')>=0
 return gates(s,d)
