"""Capture finite actual role-specific software contexts, without document callbacks."""
from pathlib import Path
import sys, json, importlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1103_pipeline import load_reader, fingerprint, read, write, now
role=sys.argv[1]; assert role in ('controller','pypdf','mupdf')
files={}; origins={}
def add(path):
    path=Path(path).resolve()
    if path.suffix.lower() in ('.py','.pyd','.dll','.exe','.zip') and path.is_file():
        files[path.as_posix()]=fingerprint(path)
if role=='controller':
    spec=read('data/metadata/E1103_input_spec.json')
    assert sys.executable.replace('\\','/').casefold()==spec['controller'].casefold()
    inherited=read('data/metadata/E1102_stage_profile_v1.json')['profile']['runtime_records']
    for item in inherited:
        assert fingerprint(item['path'])==item['sha256'];files[item['path']]=item['sha256']
    mod=None
else:
    mod=load_reader(role)
    package=Path(mod.__file__).parent
    for path in package.rglob('*'):
        if path.suffix.lower() in ('.py','.pyd','.dll'):add(path)
    if role=='mupdf':
        for p,h in read('data/metadata/E1103_offline_bootstrap.json')['selected_library_files'].items():
            assert fingerprint(R/p)==h; files[(R/p).as_posix()]=h
for name in ('json','hashlib','subprocess','os','pathlib','time','base64','struct','zlib','codecs','encodings.utf_8'):
    importlib.import_module(name)
for name,module in sorted(sys.modules.items()):
    path=getattr(module,'__file__',None)
    if path:
        p=Path(path).resolve()
        allowed=(p.is_relative_to(Path(sys.executable).parent) or p.is_relative_to(R/'tools') or p.is_relative_to(R/'envs/E1103_pdf'))
        assert allowed, (name,'module origin outside selected roots')
        if p.suffix.lower() in ('.py','.pyd','.dll') and p.is_file():
            add(p);origins[name]=p.as_posix()
add(sys.executable)
for name in ('python3.dll','python312.dll','python313.dll','vcruntime140.dll','vcruntime140_1.dll'):
    p=Path(sys.executable).parent/name
    if p.is_file():add(p)
write('data/metadata/E1103_context_'+role+'_v1.json',dict(utc=now(),role=role,
      executable=sys.executable.replace('\\','/'),version=sys.version,files=files,module_origins=origins,
      reader_module_origin=mod.__file__.replace('\\','/') if mod else None,
      selected_file_count=len(files),document_callbacks=0,
      coverage='FINITE_SELECTED_FILES_NOT_ALL_TRANSITIVE_OS_CONFIG_OR_BACKEND'))
print(role,'context captured;',len(files),'selected files; document callbacks0')
