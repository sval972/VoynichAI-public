from pathlib import Path
import sys,importlib,hashlib
NAMES=['zipfile','zlib','struct','_struct','csv','_csv','email.parser','email.feedparser','email.message','binascii','base64','hashlib','_hashlib']

def identify():
 modules=[];files={Path(sys.executable).resolve()}
 for name in NAMES:
  m=importlib.import_module(name);origin=m.__spec__.origin;file=getattr(m,'__file__',None)
  if file is not None:file=Path(file).resolve().as_posix();files.add(Path(file))
  modules.append(dict(name=name,origin=origin,file=file,builtin_or_frozen_without_file=file is None and origin in ['built-in','frozen']))
 for p in Path(sys.executable).resolve().parent.glob('python*.dll'):files.add(p.resolve())
 runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(files)]
 result=dict(interpreter=Path(sys.executable).resolve().as_posix(),modules=modules,selected_runtime_files=runtime,builtin_backing='INTERPRETER_AND_PRESENT_SHARED_PYTHON_DLLS',not_complete_OS_or_dependency_inventory=True);validate(result);return result

def validate(v):
 if [x['name'] for x in v['modules']]!=NAMES:raise ValueError('module list')
 paths={f['path'] for f in v['selected_runtime_files']}
 if v['interpreter']not in paths or not paths:raise ValueError('interpreter backing')
 for m in v['modules']:
  if m['file']is None:
   if m['origin']not in ['built-in','frozen'] or not m['builtin_or_frozen_without_file']:raise ValueError('nonfile module identity')
  elif m['file']not in paths or m['builtin_or_frozen_without_file'] or m['origin']in ['built-in','frozen']:raise ValueError('file-backed module identity')
 return True
