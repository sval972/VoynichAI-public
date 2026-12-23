import re
from datetime import datetime,timedelta
from tools import E1003_io as io
from tools.E1000_frame_A import parse
from tools.E977_headers_A import decide
KEYS=set('version slot_index creator_pid parent_pid url method request_headers started_utc finished_utc logical_open_calls source_status response_status response_url header_pairs header_decision header_representation_SHA256 complete_entity_bytes complete_entity_SHA256 partial_entity_bytes partial_entity_SHA256 error_type error_message close_error_type close_error_message read_call_returned_bytes no_redirect_or_link_follow client_metadata_not_wire_trace'.split())
def packet(path,slot):
 raw=io.local(path).read_bytes()
 if len(raw)>2**20:raise ValueError('packet cap')
 p=parse(raw);s=io.read(io.SOURCE);root=io.local(path).parent
 if type(p)is not dict or set(p)!=KEYS or p['version']!='E1003_SOURCE_PACKET_V1'or type(p['slot_index'])is not int or p['slot_index']!=slot or p['url']!=s['urls'][slot]or p['method']!='GET'or p['request_headers']!=s['request_headers']:raise ValueError('exact source slot')
 if any(type(p[k])is not int or p[k]<=0 for k in ['creator_pid','parent_pid'])or type(p['logical_open_calls'])is not int or p['logical_open_calls']not in [0,1]or p['no_redirect_or_link_follow']is not True or p['client_metadata_not_wire_trace']is not True or type(p['read_call_returned_bytes'])is not bool:raise ValueError('source process/call frame')
 times=[]
 for k in ['started_utc','finished_utc']:
  if type(p[k])is not str:raise ValueError('clock type')
  d=datetime.fromisoformat(p[k].replace('Z','+00:00'))
  if d.utcoffset()!=timedelta(0):raise ValueError('UTC')
  times.append(d)
 allowed={'COMPLETE_ENTITY','TRANSPORT_ERROR','READ_ERROR','REPORTED_URL_MISMATCH','PARTIAL_ENTITY_OVER_CAP','PARTIAL_ENTITY_LENGTH_MISMATCH','HEADER_REPRESENTATION_OVER_CAP','NOT_READY_STATUS','NOT_READY_HEADER_SCHEMA','NOT_READY_HEADER_DUPLICATE','NOT_READY_MIME','NOT_READY_CHARSET','NOT_READY_ENCODING','NOT_READY_LENGTH'}
 if times[1]<times[0]or type(p['source_status'])is not str or p['source_status']not in allowed or p['response_status']is not None and type(p['response_status'])is not int:raise ValueError('source status/clock')
 for k in ['error_type','error_message','close_error_type','close_error_message','response_url']:
  if p[k]is not None and type(p[k])is not str:raise ValueError('source string types')
 for name,count,hkey,cap in [('headers.bin',None,'header_representation_SHA256',2**20),('entity.bin','complete_entity_bytes','complete_entity_SHA256',2**20),('partial_entity.bin','partial_entity_bytes','partial_entity_SHA256',2**20+1)]:
  f=root/name;h=p[hkey]
  if h is None:
   if f.exists()or count is not None and p[count]is not None:raise ValueError('conditional absence')
  else:
   if type(h)is not str or re.fullmatch('[0-9a-f]{64}',h)is None or not f.is_file()or f.stat().st_size>cap or io.sha(f.relative_to(io.R))!=h:raise ValueError('source bytes/hash/cap')
   if count is not None and(type(p[count])is not int or p[count]!=f.stat().st_size):raise ValueError('source length')
 h=decide(p['response_status'],p['header_pairs'])
 if h!=p['header_decision']:raise ValueError('header interpretation')
 complete=p['source_status']=='COMPLETE_ENTITY'
 if complete!=(p['complete_entity_SHA256']is not None)or p['complete_entity_SHA256']is not None and p['partial_entity_SHA256']is not None:raise ValueError('complete/partial state')
 if p['partial_entity_SHA256']is not None and p['source_status']not in ['READ_ERROR','PARTIAL_ENTITY_OVER_CAP','PARTIAL_ENTITY_LENGTH_MISMATCH']:raise ValueError('partial reason')
 if complete and(h['status']!='HEADER_READY'or p['response_url']!=p['url']or p['logical_open_calls']!=1 or p['read_call_returned_bytes']is not True or p['error_type']is not None or h['declared_length']is not None and p['complete_entity_bytes']!=h['declared_length']):raise ValueError('complete admission')
 if p['source_status']in ['TRANSPORT_ERROR','READ_ERROR']and p['error_type']is None:raise ValueError('error receipt')
 if p['source_status']=='PARTIAL_ENTITY_OVER_CAP'and p['partial_entity_bytes']!=2**20+1:raise ValueError('overflow receipt')
 if p['source_status']=='PARTIAL_ENTITY_LENGTH_MISMATCH'and(p['partial_entity_SHA256']is None or h['declared_length']is None or p['partial_entity_bytes']==h['declared_length']):raise ValueError('mismatch receipt')
 value=parse((root/'entity.bin').read_bytes())if complete else None
 frame=dict(slot=slot,source_status=p['source_status'],response_status=p['response_status'],logical_open_calls=p['logical_open_calls'],complete_entity_bytes=p['complete_entity_bytes'],complete_entity_SHA256=p['complete_entity_SHA256'],partial_entity_bytes=p['partial_entity_bytes'],partial_entity_SHA256=p['partial_entity_SHA256'],packet_SHA256=io.sha(path),charset_assumed=h['charset_assumed'],started_utc=p['started_utc'],finished_utc=p['finished_utc'])
 return value,frame
def short(v,cap,nullable=False):
 if nullable and v is None:return None
 if type(v)is not str or not 0<len(v)<=cap:raise ValueError('bounded metadata string')
 return v
def repository(v):
 if type(v)is not dict or type(v.get('id'))is not int or v['id']<=0:raise ValueError('repository identity')
 full=short(v['full_name'],200);branch=short(v['default_branch'],128)
 if any(type(v[k])is not bool for k in ['private','fork','archived','disabled']):raise ValueError('repository boolean')
 license_present='license'in v;l=v.get('license');license=None
 if l is not None:
  if type(l)is not dict:raise ValueError('license metadata')
  license={k:short(l.get(k),1024 if k=='html_url'else 256,True)for k in ['name','spdx_id','html_url']}
 return dict(id=v['id'],full_name=full,private=v['private'],fork=v['fork'],archived=v['archived'],disabled=v['disabled'],default_branch=branch,default_branch_is_literal_master=branch=='master',literal_full_name_matches=full=='brendenlake/omniglot',license_field_present=license_present,license=license,license_designation_not_rights_or_permission=True)
def branch(v):
 if type(v)is not dict or type(v.get('object'))is not dict:raise ValueError('reference object')
 ref=short(v['ref'],300);kind=short(v['object']['type'],100);sha=short(v['object']['sha'],128)
 return dict(ref=ref,object_type=kind,reported_SHA1=sha,literal_ref_matches=ref=='refs/heads/master',commit_type_matches=kind=='commit',lowercase_40hex_SHA1=re.fullmatch('[0-9a-f]{40}',sha)is not None,foreign_Git_ID_not_local_migration_reference=True)
def project(paths):
 values=[];frames=[]
 for i,p in enumerate(paths):v,f=packet(p,i);values.append(v);frames.append(f)
 repo=repository(values[0])if frames[0]['source_status']=='COMPLETE_ENTITY'else None;ref=branch(values[1])if frames[1]['source_status']=='COMPLETE_ENTITY'else None
 result=None if repo is None or ref is None else repo['literal_full_name_matches']and ref['literal_ref_matches']and ref['commit_type_matches']and ref['lowercase_40hex_SHA1']
 return dict(source_frames=frames,repository=repo,branch_reference=ref,prediction_pass=result,provider_metadata_only_not_file_authorship_or_dataset_truth=True,no_retroactive_E1002_commit_identity=True)
