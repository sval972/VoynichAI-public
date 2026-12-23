import hashlib
from tools.E844_io import local
from tools.E867_archive_producer import archive

def path_rule(name,filename):
 if type(name)is not str or not 1<=len(name)<=256 or not name.isascii() or any(ord(c)<=32 or ord(c)==127 or c in '\\:<>"|?*' for c in name) or name.startswith('/'):raise ValueError('literal Windows path')
 parts=name.split('/')
 devices={'CON','PRN','AUX','NUL'}|{'COM'+str(i) for i in range(1,10)}|{'LPT'+str(i) for i in range(1,10)}
 if any(p in ['', '.', '..'] or p.endswith(('.', ' ')) or p.split('.',1)[0].upper()in devices for p in parts):raise ValueError('Windows component')
 if name.lower().endswith(('.pth','.pyc','.pyo')) or '__pycache__'in [p.lower() for p in parts] or parts[0].lower().endswith('.data'):raise ValueError('unsupported activation or relocation path')
 dist='-'.join(filename.split('-')[:2])+'.dist-info'
 if name.endswith('/entry_points.txt') and name!=dist+'/entry_points.txt':raise ValueError('non-dist-info entrypoint metadata')
 return parts

def plan(data):
 profiles=data['profiles'];files=[];payload={};prefixes={};totals=[]
 if not 1<=len(profiles)<=7 or any(type(data[k])is not int or data[k]<=0 for k in ['expected_files','expected_payload_bytes','combined_payload_cap']) or data['expected_payload_bytes']>data['combined_payload_cap'] or data['combined_payload_cap']>16777216:raise ValueError('plan count/payload cap')
 for index,p in enumerate(profiles):
  raw=local(p['source_path']).read_bytes()
  if any(type(p[k])is not int for k in ['index','expected_size','expected_non_directory_files','expected_uncompressed_bytes']) or p['index']!=index or len(raw)!=p['expected_size'] or hashlib.sha256(raw).hexdigest()!=p['expected_SHA256']:raise ValueError('source byte identity')
  rows,blobs,layout=archive(raw)
  if rows!=p['expected_members'] or len(blobs)!=p['expected_non_directory_files'] or sum(map(len,blobs.values()))!=p['expected_uncompressed_bytes']:raise ValueError('frozen member inventory mismatch')
  totals.append(dict(index=index,filename=p['filename'],source_SHA256=p['expected_SHA256'],files=len(blobs),bytes=sum(map(len,blobs.values()))))
  for name,b in blobs.items():
   parts=path_rule(name,p['filename'])
   for pos in range(1,len(parts)+1):
    prefix='/'.join(parts[:pos]);key=prefix.lower();kind='file' if pos==len(parts) else 'directory'
    if key in prefixes:
     old,oldkind=prefixes[key]
     if old!=prefix or oldkind!=kind or kind=='file':raise ValueError('file/case/prefix collision')
    else:prefixes[key]=(prefix,kind)
   files.append(dict(source_index=index,path=name,bytes=len(b),SHA256=hashlib.sha256(b).hexdigest()));payload[name]=b
 total=sum(f['bytes'] for f in files)
 if len(files)!=data['expected_files'] or total!=data['expected_payload_bytes'] or total>data['combined_payload_cap']:raise ValueError('combined exact count/bytes')
 files.sort(key=lambda f:f['path']);return dict(files=files,archive_totals=totals,file_count=len(files),payload_bytes=total),payload
