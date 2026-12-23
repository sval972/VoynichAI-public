import datetime,string
from tools import E1005_io as io
from tools.E1000_frame_B import decode
from tools.E977_headers_B import decide
FIELDS='version slot_index creator_pid parent_pid url method request_headers started_utc finished_utc logical_open_calls source_status response_status response_url header_pairs header_decision header_representation_SHA256 complete_entity_bytes complete_entity_SHA256 partial_entity_bytes partial_entity_SHA256 error_type error_message close_error_type close_error_message read_call_returned_bytes no_redirect_or_link_follow client_metadata_not_wire_trace'.split()
def packet(path,index):
 file=io.local(path)
 if file.stat().st_size>1048576:raise ValueError('packet metadata size')
 x=decode(file.read_bytes());s=io.read(io.SOURCE)
 if not isinstance(x,dict)or sorted(x)!=sorted(FIELDS):raise ValueError('packet keys')
 if x['version']!='E1005_SOURCE_PACKET_V1'or type(x['slot_index'])!=int or x['slot_index']!=index or x['url']!=s['urls'][index]or x['method']!='GET'or x['request_headers']!=s['request_headers']:raise ValueError('slot/request')
 for k in ['creator_pid','parent_pid']:
  if type(x[k])!=int or x[k]<1:raise ValueError('PID')
 if type(x['logical_open_calls'])!=int or x['logical_open_calls']not in (0,1)or x['no_redirect_or_link_follow']is not True or x['client_metadata_not_wire_trace']is not True or type(x['read_call_returned_bytes'])!=bool:raise ValueError('calls/flags')
 clocks=[]
 for k in ['started_utc','finished_utc']:
  if not isinstance(x[k],str):raise ValueError('clock')
  t=datetime.datetime.fromisoformat(x[k].replace('Z','+00:00'))
  if t.utcoffset()!=datetime.timedelta():raise ValueError('clock UTC')
  clocks.append(t)
 statuses=('COMPLETE_ENTITY','TRANSPORT_ERROR','READ_ERROR','REPORTED_URL_MISMATCH','PARTIAL_ENTITY_OVER_CAP','PARTIAL_ENTITY_LENGTH_MISMATCH','HEADER_REPRESENTATION_OVER_CAP','NOT_READY_STATUS','NOT_READY_HEADER_SCHEMA','NOT_READY_HEADER_DUPLICATE','NOT_READY_MIME','NOT_READY_CHARSET','NOT_READY_ENCODING','NOT_READY_LENGTH')
 if clocks[0]>clocks[1]or not isinstance(x['source_status'],str)or x['source_status']not in statuses or x['response_status']is not None and type(x['response_status'])!=int:raise ValueError('chronology/status')
 for k in ['response_url','error_type','error_message','close_error_type','close_error_message']:
  if x[k]is not None and not isinstance(x[k],str):raise ValueError('optional string')
 descriptors=[('headers.bin','header_representation_SHA256',None,1048576),('entity.bin','complete_entity_SHA256','complete_entity_bytes',1048576),('partial_entity.bin','partial_entity_SHA256','partial_entity_bytes',1048577)]
 for name,key,size_key,maximum in descriptors:
  target=file.parent/name;expected=x[key]
  if expected is None:
   if target.exists()or size_key is not None and x[size_key]is not None:raise ValueError('unexpected source bytes')
  else:
   if not isinstance(expected,str)or len(expected)!=64 or any(c not in '0123456789abcdef'for c in expected)or not target.is_file():raise ValueError('hash frame')
   n=target.stat().st_size
   if n>maximum or io.sha(target.relative_to(io.R))!=expected:raise ValueError('raw identity/cap')
   if size_key is not None and(type(x[size_key])!=int or x[size_key]!=n):raise ValueError('size identity')
 headers=decide(x['response_status'],x['header_pairs'])
 if headers!=x['header_decision']:raise ValueError('header decision disagreement')
 ready=x['source_status']=='COMPLETE_ENTITY'
 if ready!=(x['complete_entity_SHA256']is not None)or x['complete_entity_SHA256']is not None and x['partial_entity_SHA256']is not None:raise ValueError('source complete/partial')
 if x['partial_entity_SHA256']is not None and x['source_status']not in ('READ_ERROR','PARTIAL_ENTITY_OVER_CAP','PARTIAL_ENTITY_LENGTH_MISMATCH'):raise ValueError('partial state')
 if ready:
  if headers['status']!='HEADER_READY'or x['response_url']!=x['url']or x['logical_open_calls']!=1 or x['read_call_returned_bytes']is not True or x['error_type']is not None:raise ValueError('complete source admission')
  if headers['declared_length']is not None and headers['declared_length']!=x['complete_entity_bytes']:raise ValueError('declared source bytes')
 if x['source_status']in ('TRANSPORT_ERROR','READ_ERROR')and x['error_type']is None:raise ValueError('missing error')
 if x['source_status']=='PARTIAL_ENTITY_OVER_CAP'and x['partial_entity_bytes']!=1048577:raise ValueError('overflow length')
 if x['source_status']=='PARTIAL_ENTITY_LENGTH_MISMATCH'and(x['partial_entity_SHA256']is None or headers['declared_length']is None or x['partial_entity_bytes']==headers['declared_length']):raise ValueError('mismatched length receipt')
 value=decode((file.parent/'entity.bin').read_bytes())if ready else None
 return value,dict(slot=index,source_status=x['source_status'],response_status=x['response_status'],logical_open_calls=x['logical_open_calls'],complete_entity_bytes=x['complete_entity_bytes'],complete_entity_SHA256=x['complete_entity_SHA256'],partial_entity_bytes=x['partial_entity_bytes'],partial_entity_SHA256=x['partial_entity_SHA256'],packet_SHA256=io.sha(path),charset_assumed=headers['charset_assumed'],started_utc=x['started_utc'],finished_utc=x['finished_utc'])
