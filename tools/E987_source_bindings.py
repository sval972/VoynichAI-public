from pathlib import Path
from tools import E987_io as io
API='https://api.github.com/repos/chirila/Voynich-public/git/blobs/'
def validate_spec(s):
 if type(s)is not dict or set(s)!={'version','sources','entity_cap','private_root','no_native_or_physical_role_admission'}or s['version']!='E987_TWO_PINNED_CANDIDATES_V1'or type(s['entity_cap'])is not int or s['entity_cap']!=131072 or s['no_native_or_physical_role_admission']is not True:raise ValueError('spec')
 if type(s['sources'])is not list or len(s['sources'])!=2:raise ValueError('two sources required')
 if type(s['private_root'])is not str:raise ValueError('root')
 root=io.local(s['private_root']);q=io.R/(io.BASE+'/qualification')
 if s['private_root']!='data/raw/comparisons/lindemann_bowern/E987'and not root.is_relative_to(q):raise ValueError('source root')
 for v,role in zip(s['sources'],['diplomatic_candidate','normalized_candidate']):
  if type(v)is not dict or set(v)!={'role','repository_path','blob_SHA1','bytes','url'}or v['role']!=role or type(v['repository_path'])is not str or not v['repository_path']or type(v['blob_SHA1'])is not str or len(v['blob_SHA1'])!=40 or any(c not in '0123456789abcdef'for c in v['blob_SHA1'])or v['url']!=API+v['blob_SHA1']or type(v['bytes'])is not int or not 0<=v['bytes']<=131072:raise ValueError('pin')
def snapshot(s):
 if type(s)is not dict or type(s.get('private_root'))is not str:raise ValueError('mechanical source-root descriptor')
 root=io.local(s['private_root']);paths=[]
 if s['private_root']!='data/raw/comparisons/lindemann_bowern/E987'and not root.is_relative_to(io.R/(io.BASE+'/qualification')):raise ValueError('mechanical root scope')
 if not root.is_dir():raise ValueError('missing raw source root')
 for p in root.rglob('*'):
  if p.is_symlink():raise ValueError('raw symlink')
  if p.is_file():
   relative=p.relative_to(root).as_posix()
   if relative!='ownership.json'and relative not in [str(i)+'/'+n for i in range(2)for n in ['packet.json','headers.bin','entity.bin','partial_entity.bin']]:raise ValueError('unexpected raw path')
   if p.stat().st_size>2**20:raise ValueError('raw file cap')
   paths.append(p.relative_to(io.R).as_posix())
 if not all(io.local(s['private_root']+'/'+str(i)+'/packet.json').is_file()for i in range(2)):raise ValueError('missing packet')
 return {p:io.sha(p)for p in sorted(paths)}
