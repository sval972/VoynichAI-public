import re
from tools.E967_packet import load
def project(path):
 p=load(path);out=dict(source_status=p['source_status'],reported_status=p['response_status'],source_URL=p['url'],method=p['method'],logical_open_calls=p['logical_open_calls'],complete_header_bytes=p['complete_header_bytes'],complete_header_SHA256=p['complete_header_SHA256'],full_client_header_bytes=p['full_client_header_bytes'],full_client_header_SHA256=p['full_client_header_SHA256'],partial_header_bytes=p['partial_header_bytes'],partial_header_SHA256=p['partial_header_SHA256'],reported_error_type=p['error_type'],header_pair_count=None,location_count=None,selected_URL=None,prediction_pass=None,P1='NOT_READY_SOURCE_HEADERS',retained_entity_bytes=0,metadata_not_wire_or_article_identity=True)
 if p['source_status']!='COMPLETE_HEADERS':return out
 pairs=p['header_pairs'];out['header_pair_count']=len(pairs)
 if len(pairs)>512:return out
 locations=[]
 for row in pairs:
  if type(row)is not list or len(row)!=2 or any(type(x)is not str for x in row)or not re.fullmatch(r"[!#$%&'*+.^_`|~0-9A-Za-z-]+",row[0])or any(c in row[1]for c in ['\r','\n','\x00']):out['P1']='NOT_READY_HEADER_SCHEMA';return out
  if row[0].lower()=='location':locations.append(row[1])
 out['location_count']=len(locations)
 if len(locations)>1:out['P1']='NOT_READY_LOCATION_MULTIPLICITY';return out
 status=p['response_status']
 if status not in [200,301,302,303,307,308]:out['P1']='NOT_READY_SOURCE_STATUS';return out
 selected=locations[0]if status!=200 and len(locations)==1 and re.fullmatch(r'https://www[.]preprints[.]org/manuscript/[A-Za-z0-9/_.-]{1,240}',locations[0])else None
 out.update(selected_URL=selected,prediction_pass=selected is not None,P1='PUBLISHER_LOCATION_LITERAL_ONLY'if selected else'NO_ELIGIBLE_LOCATION_IN_HEAD_METADATA');return out
