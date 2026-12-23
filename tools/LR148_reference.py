from urllib.parse import urlparse
from tools.LR144_reference import text,blocked,anchor
from tools.LR143_reference import parse as old_parse
def plan(a):
 e={'search_query':[{'q':'"John Willis" "Art of Stenographie" "1602"'},{'q':'"John Willis" "Stenographie" digitized'}],'response_length':'long'}
 if a!=e:raise ValueError('exact search-only plan')
 return True
def primary(u):
 if not isinstance(u,str) or chr(92) in u or any(ord(c)<33 or ord(c)==127 for c in u):return False
 try:p=urlparse(u);port=p.port
 except ValueError:return False
 return p.scheme=='https' and p.hostname in ('books.google.com','archive.org','catalog.hathitrust.org','searcharchives.bl.uk','digital.bodleian.ox.ac.uk','bodleian.ox.ac.uk','collections.folger.edu','e-rara.ch','www.e-rara.ch','discovery.libraryhub.jisc.ac.uk','loc.gov','www.loc.gov','wellcomecollection.org') and port in (None,443) and p.username is None and p.password is None
def eligible(c):
 if not isinstance(c,dict):return False
 for name in ('title','url','excerpt'):
  if not isinstance(c.get(name),str) or len(c[name])==0:return False
 return primary(c['url']) and c['title'].lower().find('stenograph')>=0 and (c['title']+' '+c['excerpt']).lower().find('willis')>=0
def parse(s):
 x=old_parse(s)
 for c in x['candidates']:c['decision']={'automatic_fields_eligible':eligible(c)}
 x['selected']=[];return x
def assess(s,d):
 x=parse(s);rows=x['candidates'];assert isinstance(d['contexts'],list) and type(d['partial'])==bool and len(d['contexts'])==len(rows)
 choices=[];seen=set()
 for n in range(len(rows)):
  c=rows[n];v=d['contexts'][n]
  assert v['index']==n and v['state'] in ('EXPLICIT_WORK_RECORD','CITATION_ONLY','UNKNOWN') and isinstance(v['anchors'],list) and len(v['anchors'])>0
  for a in v['anchors']:
   assert anchor(s,a['literal'],a['start'])==a and a['start']>=c['start'] and a['end']<=c['end']
  if eligible(c) and v['state']=='EXPLICIT_WORK_RECORD' and c['url'] not in seen:choices.append(n);seen.add(c['url'])
 ready=x['status']=='COMPLETE_HEADERS' and not blocked(s) and not d['partial']
 chosen=choices[:2] if ready else []
 p1='UNKNOWN'
 if chosen:p1='PRIMARY_CATALOGUE_SEARCH_LEAD_ONLY'
 elif x['status']=='KNOWN_COMBINED_NO_RESULTS' or ready:p1='NOT_READY'
 return {'parser':x,'selected':chosen,'P1':p1,'P2':'SOURCE_NOT_ADMITTED','P3':'OPERATIVE_RULES_NOT_READY'}
