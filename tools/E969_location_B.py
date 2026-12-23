import string
from tools.E969_packet import load
def project(path):
 p=load(path);out={'source_status':p['source_status'],'reported_status':p['response_status'],'source_URL':p['url'],'method':p['method'],'logical_open_calls':p['logical_open_calls'],'complete_header_bytes':p['complete_header_bytes'],'complete_header_SHA256':p['complete_header_SHA256'],'full_client_header_bytes':p['full_client_header_bytes'],'full_client_header_SHA256':p['full_client_header_SHA256'],'partial_header_bytes':p['partial_header_bytes'],'partial_header_SHA256':p['partial_header_SHA256'],'reported_error_type':p['error_type'],'header_pair_count':None,'location_count':None,'selected_URL':None,'prediction_pass':None,'P1':'NOT_READY_SOURCE_HEADERS','retained_entity_bytes':0,'metadata_not_wire_or_article_identity':True}
 if p['source_status']!='COMPLETE_HEADERS':return out
 rows=p['header_pairs'];out['header_pair_count']=len(rows)
 if len(rows)>512:return out
 names=set(string.ascii_letters+string.digits+"!#$%&'*+-.^_`|~");loc=[]
 for row in rows:
  if type(row)!=list or len(row)!=2 or type(row[0])!=str or type(row[1])!=str or not row[0]or any(c not in names for c in row[0])or any(c in '\r\n\x00'for c in row[1]):out['P1']='NOT_READY_HEADER_SCHEMA';return out
  if row[0].lower()=='location':loc.append(row[1])
 out['location_count']=len(loc)
 if len(loc)>1:out['P1']='NOT_READY_LOCATION_MULTIPLICITY';return out
 if p['response_status']not in [200,301,302,303,307,308]:out['P1']='NOT_READY_SOURCE_STATUS';return out
 selected=None;prefix='https://www.preprints.org/manuscript/';allowed=set(string.ascii_letters+string.digits+'/_.-')
 if p['response_status']!=200 and len(loc)==1 and loc[0].startswith(prefix):
  rest=loc[0][len(prefix):]
  if len(rest)in range(1,241)and all(c in allowed for c in rest):selected=loc[0]
 out['selected_URL']=selected;out['prediction_pass']=selected is not None;out['P1']='PUBLISHER_LOCATION_LITERAL_ONLY'if selected else'NO_ELIGIBLE_LOCATION_IN_HEAD_METADATA';return out
