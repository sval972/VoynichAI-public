"""Shared mechanical I/O constraints, not header interpretation or text scanning."""
from datetime import datetime,timezone
from pathlib import Path
from tools import E987_io as io
KEYS={'version','creator_pid','parent_pid','url','method','request_headers','started_utc','finished_utc','logical_open_calls','source_status','response_status','response_url','header_pairs','header_decision','header_representation_SHA256','header_capture_truncated','header_full_bytes','header_full_SHA256','complete_entity_bytes','complete_entity_SHA256','partial_entity_bytes','partial_entity_SHA256','error_type','error_message','close_error_type','close_error_message','read_call_returned_bytes','no_redirect_or_link_follow','client_metadata_not_wire_trace'}
def load(path,expected_url):
 if io.local(path).stat().st_size>2**20:raise ValueError('packet metadata cap')
 p=io.read(path);root=io.local(path).parent
 if type(p)is not dict or set(p)!=KEYS or p['version']!='E987_SOURCE_PACKET_V1'or p['url']!=expected_url or p['method']!='GET'or p['request_headers']!=[['User-Agent','VoynichAI-SourceReadiness/1.0'],['Accept','application/json'],['Accept-Encoding','identity']]:raise ValueError('packet/schema/request')
 if type(p['logical_open_calls'])is not int or p['logical_open_calls']not in [0,1]or p['no_redirect_or_link_follow']is not True or p['client_metadata_not_wire_trace']is not True or type(p['read_call_returned_bytes'])is not bool:raise ValueError('packet call/type')
 if any(type(p[k])is not int or p[k]<=0 for k in ['creator_pid','parent_pid']):raise ValueError('packet process IDs')
 if type(p['source_status'])is not str or p['response_status']is not None and type(p['response_status'])is not int or p['response_url']is not None and type(p['response_url'])is not str or type(p['header_pairs'])is not list or any(type(row)is not list or len(row)!=2 or any(type(v)is not str for v in row)for row in p['header_pairs']):raise ValueError('reported response types')
 stamps=[]
 for key in ['started_utc','finished_utc']:
  if type(p[key])is not str:raise ValueError('UTC type')
  d=datetime.fromisoformat(p[key].replace('Z','+00:00'))
  if d.tzinfo is None or d.utcoffset()!=timezone.utc.utcoffset(d):raise ValueError('UTC')
  stamps.append(d)
 if stamps[1]<stamps[0]:raise ValueError('chronology')
 for k in ['error_type','error_message','close_error_type','close_error_message']:
  if p[k]is not None and type(p[k])is not str:raise ValueError('error metadata')
 for name,count,hashkey,cap in [('headers.bin',None,'header_representation_SHA256',2**20),('entity.bin','complete_entity_bytes','complete_entity_SHA256',131072),('partial_entity.bin','partial_entity_bytes','partial_entity_SHA256',131073)]:
  f=root/name;h=p[hashkey]
  if h is None:
   if f.exists()or count is not None and p[count]is not None:raise ValueError('conditional file/count')
  else:
   if type(h)is not str or len(h)!=64 or any(c not in '0123456789abcdef'for c in h)or not f.is_file()or f.stat().st_size>cap or io.sha(f.relative_to(io.R))!=h:raise ValueError('raw bytes/hash/cap')
   if count is not None and(type(p[count])is not int or p[count]!=f.stat().st_size):raise ValueError('raw length')
 if p['complete_entity_SHA256']is not None and p['partial_entity_SHA256']is not None:raise ValueError('complete/partial confusion')
 if p['source_status']=='COMPLETE_ENTITY'and p['complete_entity_SHA256']is None or p['source_status']!='COMPLETE_ENTITY'and p['complete_entity_SHA256']is not None:raise ValueError('complete source state')
 if p['partial_entity_SHA256']is not None and p['source_status']not in ['READ_ERROR','PARTIAL_ENTITY_OVER_CAP','PARTIAL_ENTITY_LENGTH_MISMATCH']:raise ValueError('partial source state')
 if p['source_status']in ['READ_ERROR','TRANSPORT_ERROR']and p['error_type']is None:raise ValueError('error receipt')
 if p['source_status']=='PARTIAL_ENTITY_OVER_CAP'and p['partial_entity_bytes']!=131073:raise ValueError('overflow evidence')
 if p['source_status']=='PARTIAL_ENTITY_LENGTH_MISMATCH'and(p['partial_entity_SHA256']is None or type(p['header_decision'])is not dict or p['header_decision'].get('declared_length')is None or p['partial_entity_bytes']==p['header_decision']['declared_length']):raise ValueError('length mismatch evidence')
 if p['logical_open_calls']==0 and(p['source_status']!='TRANSPORT_ERROR'or p['header_representation_SHA256']is not None or p['response_status']is not None or p['response_url']is not None or p['header_pairs']):raise ValueError('pre-open source state')
 if type(p['header_capture_truncated'])is not bool:raise ValueError('header capture flag')
 if p['header_representation_SHA256']is None:
  if p['header_full_bytes']is not None or p['header_full_SHA256']is not None or p['header_capture_truncated']:raise ValueError('missing header capture')
 else:
  if type(p['header_full_bytes'])is not int or p['header_full_bytes']<0 or type(p['header_full_SHA256'])is not str or len(p['header_full_SHA256'])!=64 or any(c not in '0123456789abcdef'for c in p['header_full_SHA256']):raise ValueError('header capture descriptor')
  if p['header_capture_truncated']:
   if p['header_full_bytes']<=2**20 or (root/'headers.bin').stat().st_size!=2**20 or p['header_pairs']or p['source_status']!='HEADER_CAPTURE_OVER_CAP':raise ValueError('header prefix capture')
  elif p['header_full_bytes']!=(root/'headers.bin').stat().st_size or p['header_full_SHA256']!=p['header_representation_SHA256']:raise ValueError('complete header capture')
 return p,root
