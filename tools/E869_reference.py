from pathlib import Path
from hashlib import sha256
import os
from tools.E844_io import local
from tools.E867_archive_reference import archive

def path_rule(name,filename):
 if not isinstance(name,str) or len(name)<1 or len(name)>256 or name[0]=='/' or any(ord(c)<33 or ord(c)>126 or c in ':\\<>"|?*' for c in name):raise ValueError('literal path')
 pieces=name.split('/')
 for p in pieces:
  if p in ('','.','..') or p[-1:]in ('.',' '):raise ValueError('component')
  stem=p.partition('.')[0].upper()
  if stem in ('CON','PRN','AUX','NUL') or len(stem)==4 and stem[:3]in ('COM','LPT') and stem[3]in '123456789':raise ValueError('reserved device')
 lower=name.lower()
 if lower.endswith('.pth') or lower.endswith('.pyc') or lower.endswith('.pyo') or any(p.lower()=='__pycache__' for p in pieces) or pieces[0].lower().endswith('.data'):raise ValueError('activation/relocation path')
 expected=filename.split('-')[0]+'-'+filename.split('-')[1]+'.dist-info/entry_points.txt'
 if name.endswith('/entry_points.txt') and name!=expected:raise ValueError('entrypoint location')
 return pieces

def plan(data):
 profiles=data['profiles']
 if len(profiles)not in range(1,8) or any(type(data[k])!=int or data[k]<1 for k in ('expected_files','expected_payload_bytes','combined_payload_cap')) or data['expected_payload_bytes']>data['combined_payload_cap'] or data['combined_payload_cap']>2**24:raise ValueError('plan count/bytes')
 output=[];totals=[];known={}
 for i,p in enumerate(profiles):
  raw=local(p['source_path']).read_bytes()
  if any(type(p[k])!=int for k in ('index','expected_size','expected_non_directory_files','expected_uncompressed_bytes')) or p['index']!=i or len(raw)!=p['expected_size'] or sha256(raw).hexdigest()!=p['expected_SHA256']:raise ValueError('source identity')
  rows,contents,layout=archive(raw)
  if rows!=p['expected_members'] or len(contents)!=p['expected_non_directory_files'] or sum(len(b) for b in contents.values())!=p['expected_uncompressed_bytes']:raise ValueError('member inventory')
  totals.append({'index':i,'filename':p['filename'],'source_SHA256':p['expected_SHA256'],'files':len(contents),'bytes':sum(len(b) for b in contents.values())})
  for name,b in contents.items():
   pieces=path_rule(name,p['filename']);prefix=''
   for j,piece in enumerate(pieces):
    prefix=prefix+'/'+piece if prefix else piece;kind='file' if j==len(pieces)-1 else 'directory';lower=prefix.lower()
    if lower in known:
     previous,previous_kind=known[lower]
     if prefix!=previous or kind!=previous_kind or kind=='file':raise ValueError('prefix/case/file collision')
    else:known[lower]=(prefix,kind)
   output.append({'source_index':i,'path':name,'bytes':len(b),'SHA256':sha256(b).hexdigest()})
 output.sort(key=lambda v:v['path']);amount=sum(v['bytes'] for v in output)
 if len(output)!=data['expected_files'] or amount!=data['expected_payload_bytes'] or amount>data['combined_payload_cap']:raise ValueError('combined count/byte identity')
 return {'files':output,'archive_totals':totals,'file_count':len(output),'payload_bytes':amount}

def verify_filesystem(data,expected):
 root=local(data['overlay_root']);site=local(data['overlay_site']);assert site==root/'Lib/site-packages' and root.is_dir();wanted={f['path']:f for f in expected['files']};allowed={'Lib','Lib/site-packages'}
 for name in wanted:
  parts=name.split('/')
  for j in range(1,len(parts)):allowed.add('Lib/site-packages/'+'/'.join(parts[:j]))
 observed=[];directories=[]
 for top,dirs,files in os.walk(root,followlinks=False):
  for basename in dirs+files:
   p=Path(top)/basename;attrs=getattr(os.lstat(p),'st_file_attributes',0)
   if attrs&0x400 or p.is_symlink():raise ValueError('reparse/symlink path')
  for basename in dirs:
   relative=(Path(top)/basename).relative_to(root).as_posix()
   if relative not in allowed:raise ValueError('unexpected directory')
   directories.append(relative)
  for basename in files:
   p=Path(top)/basename
   if not p.is_relative_to(site) or not p.is_file():raise ValueError('unexpected root file')
   name=p.relative_to(site).as_posix()
   if name not in wanted:raise ValueError('unexpected file')
   b=p.read_bytes();f=wanted[name]
   if len(b)!=f['bytes'] or sha256(b).hexdigest()!=f['SHA256']:raise ValueError('destination size/hash')
   observed.append(dict(source_index=f['source_index'],path=name,bytes=len(b),SHA256=sha256(b).hexdigest()))
 observed.sort(key=lambda v:v['path'])
 if observed!=expected['files'] or set(directories)!=allowed:raise ValueError('missing file/directory coverage')
 return dict(file_count=len(observed),payload_bytes=sum(x['bytes'] for x in observed),files=observed,all_exact=True)
