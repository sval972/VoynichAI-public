from pathlib import Path
import os
from tools.E844_io import read,local,R

def inputs(source,base,reg):
 if source==reg:
  value=read(reg);return {k:value[k] for k in ['profiles','overlay_root','overlay_site','expected_files','expected_payload_bytes','combined_payload_cap']}
 assert local(source).is_relative_to(local(base+'/qualification'));return read(source)['inputs']

def confined(data,base,synthetic):
 requested=R/data['overlay_root']
 for p in [requested,*requested.parents]:
  if not p.is_relative_to(R):break
  if os.path.lexists(p) and (getattr(os.lstat(p),'st_file_attributes',0)&0x400 or p.is_symlink()):raise ValueError('target ancestor reparse point')
 root=local(data['overlay_root']);site=local(data['overlay_site'])
 if site!=root/'Lib/site-packages':raise ValueError('fixed site structure')
 if synthetic:
  if not root.is_relative_to(local(base+'/qualification')):raise ValueError('synthetic target root')
  for p in data['profiles']:
   if not local(p['source_path']).is_relative_to(local(base+'/qualification')):raise ValueError('synthetic source path')
 else:
  reg=read('data/metadata/E869_preregistration.json')
  if data['overlay_root']!=reg['overlay_root'] or data['overlay_site']!=reg['overlay_site'] or data['profiles']!=reg['profiles']:raise ValueError('actual fixed source/target plan')
 return root,site
