import csv,io as textio,hashlib
from tools import E871_io as io
from tools.LR154_reference import check_scalars
def normalize(base,relative=''):
 base=base.replace('\\','/')
 if len(base)<3 or base[1:3]!=':/' or base[0]not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ':raise ValueError('absolute drive base')
 stack=[]
 for component in (base[3:]+'/'+relative.replace('\\','/')).split('/'):
  if component in ['', '.']:continue
  if component=='..':
   if stack:stack.pop()
  else:stack.append(component)
 return base[:2],stack
def classify(site,root,name):
 if name=='' or name.startswith('/') or name.startswith('\\') or any(c in name for c in [':',chr(0)]):return {'classification':'INVALID_PATH','normalized_path':None,'generated_bytecode':False}
 drive,components=normalize(site,name);rd,rc=normalize(root);inside=drive.lower()==rd.lower() and [c.lower() for c in components[:len(rc)]]==[c.lower() for c in rc];path=drive+'/'+('/'.join(components));generated=any(c.lower()=='__pycache__' for c in components) or path.lower().endswith('.pyc') or path.lower().endswith('.pyo')
 return {'classification':'IN_ROOT' if inside else 'OUTSIDE_ROOT','normalized_path':path,'generated_bytecode':generated}
def analyze(data):
 caps={'profiles':31,'rows_per_profile':40000,'total_rows':100000,'record_bytes':16777216,'total_raw_bytes':67108864,'field_chars':16384};limits=data['limits'];profiles=[];total=rawtotal=0
 for key in caps:
  if type(limits[key])!=int or limits[key]<1 or limits[key]>caps[key]:raise ValueError('limit value')
 if len(data['profiles'])not in range(1,limits['profiles']+1):raise ValueError('profile count')
 for index,p in enumerate(data['profiles']):
  source=io.local(p['source'])
  if source.stat().st_size>limits['record_bytes']:raise ValueError('raw length before read')
  raw=source.read_bytes();rawtotal+=len(raw)
  if rawtotal>limits['total_raw_bytes'] or hashlib.sha256(raw).hexdigest()!=p['source_SHA256']:raise ValueError('raw bound/identity')
  literal=list(csv.reader(textio.StringIO(check_scalars(raw.decode('utf-8',errors='strict')),newline=''),strict=True));records=[]
  if len(literal)>limits['rows_per_profile']:raise ValueError('profile count')
  for ordinal,fields in enumerate(literal):
   total+=1
   if total>limits['total_rows'] or len(fields)!=3 or max(map(len,fields))>limits['field_chars']:raise ValueError('row structure/limit')
   r=classify(p['direct_site'],p['allowed_payload_root'],fields[0]);r.update(row_index=ordinal,RECORD_name=fields[0],declared_hash=fields[1],declared_size=fields[2]);records.append(r)
  profiles.append(dict(index=index,name=p['name'],direct_site=p['direct_site'],allowed_payload_root=p['allowed_payload_root'],source=p['source'],source_SHA256=p['source_SHA256'],rows=records))
 return dict(profiles=profiles,total_literal_rows=total,total_raw_bytes=rawtotal,lexical_only_no_target_stat_resolve_readlink_or_payload_read=True)
