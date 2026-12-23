import os,stat
from pathlib import Path
class Context:
 def __init__(self,root,canonical,parts):self.root=root;self.canonical=canonical;self.parts=parts
def inspected(path):
 value=os.lstat(path)
 if value.st_mode&stat.S_IFLNK==stat.S_IFLNK or getattr(value,'st_file_attributes',0)&0x400:raise ValueError('reparse refused during ordered traversal')
 return value
def valid_piece(piece):
 stem=piece.split('.')[0].upper();reserved=stem in ('CON','PRN','AUX','NUL') or len(stem)==4 and stem[:3]in ('COM','LPT') and stem[-1]in '123456789'
 if reserved or piece[-1:]in ('.',' ') or any(ord(c)<32 or c in ':<>"|?*' for c in piece):raise ValueError('unsupported Windows path component')
def inside(path,root):
 try:return os.path.normcase(os.path.commonpath([path,root]))==os.path.normcase(root)
 except ValueError:return False
def prepare(profile):
 root=os.path.abspath(profile['allowed_payload_root']);site=os.path.abspath(profile['direct_site'])
 if not os.path.isabs(root) or not inside(site,root):raise ValueError('absolute software base containment')
 if not stat.S_ISDIR(inspected(root).st_mode):raise ValueError('root directory required')
 canonical=os.path.realpath(root);relative=os.path.relpath(site,root);pieces=[] if relative=='.' else relative.replace('\\','/').split('/');cursor=root
 for piece in pieces:
  valid_piece(piece);cursor=os.path.join(cursor,piece)
  if not stat.S_ISDIR(inspected(cursor).st_mode):raise ValueError('site directory required')
 return {**profile,'_walk_context':Context(root,canonical,pieces)}
def record_path(profile,name):
 if not isinstance(name,str) or name=='' or name[0]in '/\\' or any(c in name for c in [':',chr(0)]):raise ValueError('relative record name required')
 context=profile.get('_walk_context')
 if type(context)is not Context:context=prepare(profile)['_walk_context']
 cursor=context.root;current_stat=inspected(cursor)
 if not stat.S_ISDIR(current_stat.st_mode):raise ValueError('software root not directory')
 for piece in context.parts+name.replace('\\','/').split('/'):
  if piece=='' or piece=='.':continue
  if not stat.S_ISDIR(current_stat.st_mode):raise ValueError('file used as intermediate directory')
  if piece=='..':
   candidate=os.path.dirname(cursor)
   if not inside(candidate,context.root):raise ValueError('transient software escape')
  else:valid_piece(piece);candidate=os.path.join(cursor,piece)
  if not inside(candidate,context.root):raise ValueError('ordered containment')
  current_stat=inspected(candidate);cursor=candidate
 canonical=os.path.realpath(cursor)
 if not inside(canonical,context.canonical):raise ValueError('canonical software escape')
 inspected(cursor);return Path(canonical)
