"""Shared mechanical capture contract, not source semantics."""
from datetime import datetime,timezone
from tools import E1035_io as io
from tools.E1035_header_gate import gate,CAP
from tools.E1035_request import URL,HEADERS
KEYS=set('version creator_pid parent_pid url method request_headers started_utc finished_utc logical_open_calls entity_read_calls explicit_observed_body_bytes entity_retained_bytes entity_SHA256 body_file_created body_EOF body_complete source_status response_status response_url header_pairs header_gate complete_header_bytes complete_header_SHA256 full_client_header_bytes full_client_header_SHA256 partial_header_bytes partial_header_SHA256 error_type error_message close_error_type close_error_message no_redirect_follow client_metadata_not_wire_trace'.split())
def digest(v):return type(v)is str and len(v)==64 and all(c in '0123456789abcdef' for c in v)
def load(path):
 assert io.local(path).stat().st_size<=2**20;p=io.read(path);root=io.local(path).parent
 assert type(p)is dict and set(p)==KEYS and p['version']=='E1035_GET_PACKET_V1' and p['url']==URL and p['method']=='GET' and p['request_headers']==HEADERS
 assert all(type(p[k])is int and p[k]>0 for k in ['creator_pid','parent_pid']) and type(p['logical_open_calls'])is int and p['logical_open_calls']in [0,1]
 assert type(p['entity_read_calls'])is int and 0<=p['entity_read_calls']<=CAP+2 and type(p['explicit_observed_body_bytes'])is int and 0<=p['explicit_observed_body_bytes']<=CAP+1 and type(p['entity_retained_bytes'])is int and 0<=p['entity_retained_bytes']<=CAP
 assert all(type(p[k])is bool for k in ['body_file_created','body_EOF','body_complete']) and p['no_redirect_follow'] is p['client_metadata_not_wire_trace'] is True
 times=[]
 for k in ['started_utc','finished_utc']:
  assert type(p[k])is str;d=datetime.fromisoformat(p[k].replace('Z','+00:00'));assert d.tzinfo is not None and d.utcoffset()==timezone.utc.utcoffset(d);times.append(d)
 assert times[0]<=times[1]
 assert p['response_status'] is None or type(p['response_status'])is int
 assert p['response_url'] is None or type(p['response_url'])is str
 assert all(p[k] is None or type(p[k])is str for k in ['error_type','error_message','close_error_type','close_error_message'])
 for name,prefix,cap in [('headers.bin','complete_header',2**20),('partial_headers.bin','partial_header',65536)]:
  f=root/name;n=p[prefix+'_bytes'];h=p[prefix+'_SHA256']
  if h is None:assert n is None and not f.exists()
  else:assert type(n)is int and 0<=n<=cap and digest(h) and f.is_file() and f.stat().st_size==n and io.sha(f.relative_to(io.R))==h
 n=p['full_client_header_bytes'];h=p['full_client_header_SHA256']
 if n is None:assert h is None and p['complete_header_SHA256'] is p['partial_header_SHA256'] is None
 else:
  assert type(n)is int and n>=0 and digest(h)
  if p['complete_header_SHA256'] is not None:assert p['complete_header_bytes']==n and p['complete_header_SHA256']==h and p['partial_header_SHA256'] is None
  else:assert n>2**20 and p['partial_header_bytes']==65536
 if p['header_pairs'] is not None:
  assert p['complete_header_SHA256'] is not None and p['header_gate']==gate(p['response_status'],p['response_url'],p['header_pairs'],URL)
 else:assert p['header_gate'] is None or p['source_status']=='HEADER_PAIR_METADATA_OVER_CAP'
 f=root/'retained_entity.bin'
 if not p['body_file_created']:
  assert not f.exists() and p['entity_SHA256'] is None and p['entity_read_calls']==p['explicit_observed_body_bytes']==p['entity_retained_bytes']==0 and p['body_EOF'] is p['body_complete'] is False
 else:
  assert p['header_gate']['eligible'] is True and f.is_file() and f.stat().st_size==p['entity_retained_bytes']==min(CAP,p['explicit_observed_body_bytes']) and digest(p['entity_SHA256']) and io.sha(f.relative_to(io.R))==p['entity_SHA256']
 if p['body_complete']:
  assert p['body_file_created'] and p['body_EOF'] and p['entity_read_calls']>0 and p['entity_retained_bytes']==p['explicit_observed_body_bytes'] and p['header_gate']['declared_length'] in [None,p['entity_retained_bytes']]
 assert p['source_status'] in ['CAPTURE_ERROR','TRANSPORT_ERROR','PARTIAL_HEADERS_OVER_CAP','HEADER_REFUSAL','PARTIAL_BODY','COMPLETE_BODY','CLOSE_ERROR','HEADER_PAIR_METADATA_OVER_CAP']
 if p['source_status']=='COMPLETE_BODY':assert p['body_complete'] and p['error_type'] is p['close_error_type'] is None
 if p['source_status']=='TRANSPORT_ERROR':assert p['error_type'] is not None and not p['body_file_created']
 if p['source_status']=='CLOSE_ERROR':assert p['close_error_type'] is not None
 if p['source_status']=='PARTIAL_HEADERS_OVER_CAP':assert p['partial_header_bytes']==65536 and not p['body_file_created']
 if p['logical_open_calls']==0:assert p['response_status'] is None and p['response_url'] is None and not p['body_file_created']
 return p
