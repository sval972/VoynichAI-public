"""Shared mechanical packet/hash/presence constraints; no location interpretation."""
from datetime import datetime,timezone
from tools import E1026_io as io
KEYS={'version','creator_pid','parent_pid','url','method','request_headers','started_utc','finished_utc','logical_open_calls','source_status','response_status','response_url','header_pairs','complete_header_bytes','complete_header_SHA256','full_client_header_bytes','full_client_header_SHA256','partial_header_bytes','partial_header_SHA256','error_type','error_message','close_error_type','close_error_message','entity_read_calls','entity_retained_bytes','no_redirect_follow','client_metadata_not_wire_trace'}
def load(path):
 if io.local(path).stat().st_size>2**20:raise ValueError('packet cap')
 p=io.read(path);root=io.local(path).parent
 if type(p)is not dict or set(p)!=KEYS or p['version']!='E1026_HEAD_PACKET_V1'or p['url']!='http://amadi.univ-lr.fr/ICFHR2016_Contest/index.php/download-123'or p['method']!='HEAD'or p['request_headers']!=[['User-Agent','VoynichAI-SourceReadiness/1.0'],['Accept','*/*'],['Accept-Encoding','identity']]:raise ValueError('request schema')
 if any(type(p[k])is not int or p[k]<=0 for k in ['creator_pid','parent_pid'])or type(p['logical_open_calls'])is not int or p['logical_open_calls']not in [0,1]or any(type(p[k])is not int or p[k]!=0 for k in ['entity_read_calls','entity_retained_bytes'])or p['no_redirect_follow']is not True or p['client_metadata_not_wire_trace']is not True:raise ValueError('process/call contract')
 if p['response_status']is not None and type(p['response_status'])is not int or p['response_url']is not None and type(p['response_url'])is not str or p['header_pairs']is not None and type(p['header_pairs'])is not list:raise ValueError('reported types')
 dates=[]
 for k in ['started_utc','finished_utc']:
  if type(p[k])is not str:raise ValueError('UTC type')
  d=datetime.fromisoformat(p[k].replace('Z','+00:00'))
  if d.tzinfo is None or d.utcoffset()!=timezone.utc.utcoffset(d):raise ValueError('UTC offset')
  dates.append(d)
 if dates[1]<dates[0]:raise ValueError('chronology')
 for k in ['error_type','error_message','close_error_type','close_error_message']:
  if p[k]is not None and type(p[k])is not str:raise ValueError('error type')
 for name,prefix,cap in [('headers.bin','complete_header',2**20),('partial_headers.bin','partial_header',65536)]:
  f=root/name;n=p[prefix+'_bytes'];h=p[prefix+'_SHA256']
  if h is None:
   if n is not None or f.exists():raise ValueError('conditional header file')
  elif type(n)is not int or not 0<=n<=cap or type(h)is not str or len(h)!=64 or any(c not in '0123456789abcdef'for c in h)or not f.is_file()or f.stat().st_size!=n or io.sha(f.relative_to(io.R))!=h:raise ValueError('header size/hash')
 if(root/'entity.bin').exists()or p['complete_header_SHA256']is not None and p['partial_header_SHA256']is not None:raise ValueError('body/complete-partial confusion')
 state=p['source_status']
 if state not in ['TRANSPORT_ERROR','COMPLETE_HEADERS','REPORTED_URL_MISMATCH','PARTIAL_HEADERS_OVER_CAP','HEADER_PAIR_METADATA_OVER_CAP','HEADER_PAIRS_UNAVAILABLE']:raise ValueError('source state')
 n=p['full_client_header_bytes'];h=p['full_client_header_SHA256']
 if n is None:
  if h is not None or p['complete_header_SHA256']is not None or p['partial_header_SHA256']is not None:raise ValueError('full represented-header absence')
 elif type(n)is not int or n<0 or type(h)is not str or len(h)!=64 or any(c not in '0123456789abcdef'for c in h):raise ValueError('full represented-header metadata')
 if state=='TRANSPORT_ERROR':
  if p['error_type']is None or p['complete_header_SHA256']is not None or p['partial_header_SHA256']is not None:raise ValueError('transport receipt')
 else:
  if p['logical_open_calls']!=1 or type(p['response_status'])is not int or p['response_url']is None:raise ValueError('response receipt')
  if state=='PARTIAL_HEADERS_OVER_CAP':
   if n is None or n<=2**20 or p['partial_header_bytes']!=65536 or p['header_pairs']is not None:raise ValueError('oversize prefix')
  elif p['complete_header_bytes']!=n or p['complete_header_SHA256']!=h or p['header_pairs']is None and state not in ['HEADER_PAIR_METADATA_OVER_CAP','HEADER_PAIRS_UNAVAILABLE']:raise ValueError('complete represented headers')
  if state=='HEADER_PAIRS_UNAVAILABLE'and p['error_type']is None:raise ValueError('pair-collection error')
  if state=='COMPLETE_HEADERS'and p['response_url']!=p['url']or state=='REPORTED_URL_MISMATCH'and p['response_url']==p['url']:raise ValueError('reported URL state')
 if p['logical_open_calls']==0 and(state!='TRANSPORT_ERROR'or p['response_status']is not None or p['response_url']is not None or p['header_pairs']is not None):raise ValueError('pre-call receipt')
 return p
