import hashlib
from tools import E1033_io as io
def digest(v):return type(v)is str and len(v)==64 and all(c in '0123456789abcdef'for c in v)
def load(entry,role,c,owned=False):
 assert role in ['A','B']and type(entry)is dict and set(entry)=={'path','SHA256'}and digest(entry['SHA256']);path=io.local(entry['path'])
 if owned:assert path.is_relative_to(io.local(io.BASE+'/qualification'))
 else:assert entry['path']=='results/E1002/v1/run/'+role+'.json'
 assert path.stat().st_size<=65536 and io.sha(entry['path'])==entry['SHA256']
 v=io.read(entry['path']);assert type(v)is dict and v['role']==role and v['status']=='COMPLETE'and type(v['pid'])is int and v['pid']>0 and type(v['parent_pid'])is int and v['parent_pid']>0
 p=v['projection'];assert type(p)is dict and p['explicit_tool_or_service_error']is False and p['complete_admitted_representation']is True and p['representation']in ['STRING','ORDERED_TEXT_BLOCKS','CANONICAL_JSON']
 for k in ['window_scalars','full_representation_scalars','omitted_scalars']:assert type(c[k])is int and type(p[k])is int and c[k]==p[k]
 assert 0<=p['window_scalars']<=4096 and p['omitted_scalars']>0 and p['full_representation_scalars']==p['window_scalars']+p['omitted_scalars']
 window=p['window'];assert type(window)is str and len(window)==p['window_scalars']and digest(c['window_UTF8_SHA256'])and p['window_UTF8_SHA256']==c['window_UTF8_SHA256']==hashlib.sha256(window.encode('utf8')).hexdigest()
 assert digest(p['full_representation_UTF8_SHA256'])and digest(p['omitted_UTF8_SHA256'])and type(p['serialized_return_bytes'])is int and 0<=p['serialized_return_bytes']<=2**21
 return window,dict(window_UTF8_SHA256=p['window_UTF8_SHA256'],window_scalars=p['window_scalars'],full_original_representation_scalars=p['full_representation_scalars'],closed_omitted_scalars=p['omitted_scalars'],original_raw_return_and_closed_suffix_never_loaded=True)
