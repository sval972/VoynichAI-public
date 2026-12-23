from pathlib import Path
from typing import NamedTuple
import os,stat
class Context(NamedTuple):
 raw_root:Path
 canonical_root:Path
 site_components:tuple
def info(path):
 value=os.lstat(path)
 if stat.S_ISLNK(value.st_mode) or getattr(value,'st_file_attributes',0)&1024:raise ValueError('ordered walk reparse node')
 return value
def component(name):
 devices={'CON','PRN','AUX','NUL'}|{'COM'+str(i) for i in range(1,10)}|{'LPT'+str(i) for i in range(1,10)}
 if name.endswith(('.', ' ')) or name.split('.',1)[0].upper()in devices or any(ord(c)<32 or c in '<>"|?*:' for c in name):raise ValueError('ambiguous Windows component')
def prepare(profile):
 raw_root=Path(profile['allowed_payload_root']).absolute();raw_site=Path(profile['direct_site']).absolute()
 if not raw_root.is_absolute() or not raw_site.is_relative_to(raw_root):raise ValueError('raw software root/site boundary')
 if not stat.S_ISDIR(info(raw_root).st_mode):raise ValueError('software root directory')
 canonical=raw_root.resolve();site_parts=raw_site.relative_to(raw_root).parts;current=raw_root
 for part in site_parts:
  component(part);current=current/part
  if not stat.S_ISDIR(info(current).st_mode):raise ValueError('software site directory')
 return {**profile,'_walk_context':Context(raw_root,canonical,tuple(site_parts))}
def record_path(profile,name):
 if type(name)is not str or not name or name.startswith(('/','\\')) or ':'in name or '\x00'in name:raise ValueError('relative installed RECORD path')
 context=profile.get('_walk_context')
 if not isinstance(context,Context):context=prepare(profile)['_walk_context']
 current=context.raw_root;value=info(current)
 if not stat.S_ISDIR(value.st_mode):raise ValueError('root is not directory')
 for part in [*context.site_components,*name.replace('\\','/').split('/')]:
  if part in ['', '.']:continue
  if not stat.S_ISDIR(value.st_mode):raise ValueError('non-directory before another component')
  if part=='..':
   candidate=current.parent
   if not candidate.is_relative_to(context.raw_root):raise ValueError('transient path outside exact software root')
  else:component(part);candidate=current/part
  if not candidate.is_relative_to(context.raw_root):raise ValueError('ordered software boundary')
  value=info(candidate);current=candidate
 final=current.resolve()
 if not final.is_relative_to(context.canonical_root):raise ValueError('resolved software root boundary')
 info(current);return final
