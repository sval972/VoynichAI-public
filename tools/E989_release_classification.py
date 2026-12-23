from pathlib import Path,PurePosixPath
import ast,hashlib
def classify(paths,root):
 root=Path(root).resolve();active=[];inert=[];bindings={}
 if type(paths)not in [list,set,tuple]or len(paths)!=len(set(paths)):raise ValueError('unique paths required')
 for name in sorted(paths):
  if type(name)is not str or not name or any(c in name for c in ['\\','\0','\r','\n',':'])or PurePosixPath(name).is_absolute()or any(p in ['', '.', '..']for p in name.split('/'))or PurePosixPath(name).as_posix()!=name:raise ValueError('canonical relative path required')
  unresolved=root/name;file=unresolved.resolve()
  if not file.is_relative_to(root)or not file.is_file():raise ValueError('missing or escaped file')
  cursor=unresolved
  while cursor!=root:
   if cursor.is_symlink():raise ValueError('symlink artifact')
   cursor=cursor.parent
  with file.open('rb')as handle:
   digest=hashlib.file_digest(handle,'sha256').hexdigest()
  bindings[name]=digest
  if name.startswith('tools/')and name.endswith('.py'):
   ast.parse(file.read_bytes().decode('utf8'));active.append(name)
  else:inert.append(name)
 return dict(active_executable_code_paths=active,inert_hashed_artifact_paths=inert,bindings=bindings,archived_source_not_AST_parsed_imported_or_executed=True)
