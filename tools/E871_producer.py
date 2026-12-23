import ntpath,csv,io as textio,hashlib
from tools import E871_io as io
def classify(site,root,name):
 if not name or name[0]in '/\\' or ':'in name or '\x00'in name:return dict(classification='INVALID_PATH',normalized_path=None,generated_bytecode=False)
 for base in [site,root]:
  drive,tail=ntpath.splitdrive(base)
  if len(drive)!=2 or drive[1]!=':' or not drive[0].isascii() or not drive[0].isalpha() or not tail.startswith(('/','\\')):raise ValueError('absolute Windows base required')
 target=ntpath.normpath(ntpath.join(site,name));root=ntpath.normpath(root)
 try:inside=ntpath.normcase(ntpath.commonpath([target,root]))==ntpath.normcase(root)
 except ValueError:inside=False
 normalized=target.replace('\\','/');parts=normalized.lower().split('/');generated=normalized.lower().endswith(('.pyc','.pyo')) or '__pycache__'in parts
 return dict(classification='IN_ROOT' if inside else 'OUTSIDE_ROOT',normalized_path=normalized,generated_bytecode=generated)
def analyze(data):
 limits=data['limits'];profiles=[];total_rows=total_raw=0
 if not 1<=len(data['profiles'])<=31:raise ValueError('profile cap')
 for key,maxn in dict(profiles=31,rows_per_profile=40000,total_rows=100000,record_bytes=16777216,total_raw_bytes=67108864,field_chars=16384).items():
  if type(limits[key])is not int or not 1<=limits[key]<=maxn:raise ValueError('limit schema')
 if len(data['profiles'])>limits['profiles']:raise ValueError('profile limit')
 for index,p in enumerate(data['profiles']):
  source=io.local(p['source'])
  if source.stat().st_size>limits['record_bytes']:raise ValueError('raw RECORD cap before read')
  b=source.read_bytes();total_raw+=len(b)
  if hashlib.sha256(b).hexdigest()!=p['source_SHA256'] or total_raw>limits['total_raw_bytes']:raise ValueError('raw identity/total bound')
  rows=list(csv.reader(textio.StringIO(io.scalar(b.decode('utf8',errors='strict')),newline=''),strict=True))
  if len(rows)>limits['rows_per_profile']:raise ValueError('profile row cap')
  records=[]
  for ordinal,fields in enumerate(rows):
   total_rows+=1
   if total_rows>limits['total_rows'] or len(fields)!=3 or any(len(s)>limits['field_chars'] for s in fields):raise ValueError('row schema/cap')
   name,h,size=fields;records.append(dict(row_index=ordinal,RECORD_name=name,declared_hash=h,declared_size=size,**classify(p['direct_site'],p['allowed_payload_root'],name)))
  profiles.append(dict(index=index,name=p['name'],direct_site=p['direct_site'],allowed_payload_root=p['allowed_payload_root'],source=p['source'],source_SHA256=p['source_SHA256'],rows=records))
 return dict(profiles=profiles,total_literal_rows=total_rows,total_raw_bytes=total_raw,lexical_only_no_target_stat_resolve_readlink_or_payload_read=True)
