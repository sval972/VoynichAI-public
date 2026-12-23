"""Fresh finite software capture in each actual context; no document APIs."""
from pathlib import Path
import sys,importlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1104_pipeline import load_reader,fingerprint,read,write,now
role=sys.argv[1];assert role in ('controller','pypdf','mupdf')
files={};origins={}
def add(p):
    p=Path(p).resolve()
    if p.suffix.lower() in ('.py','.pyd','.dll','.exe','.zip') and p.is_file():files[p.as_posix()]=fingerprint(p)
if role=='controller':
    assert sys.executable.replace('\\','/').casefold()==read('data/metadata/E1104_input_spec.json')['controller'].casefold()
    for item in read('data/metadata/E1102_stage_profile_v1.json')['profile']['runtime_records']:
        assert fingerprint(item['path'])==item['sha256'];files[item['path']]=item['sha256']
    mod=None
else:
    mod=load_reader(role)
    for p in Path(mod.__file__).parent.rglob('*'):
        if p.suffix.lower() in ('.py','.pyd','.dll'):add(p)
    if role=='mupdf':
        for p,h in read('data/metadata/E1103_offline_bootstrap.json')['selected_library_files'].items():
            assert fingerprint(R/p)==h;files[(R/p).as_posix()]=h
for name in ('json','hashlib','subprocess','os','pathlib','time','base64','struct','zlib','codecs','encodings.utf_8'):
    importlib.import_module(name)
for name,module in sorted(sys.modules.items()):
    origin=getattr(module,'__file__',None)
    if origin:
        p=Path(origin).resolve()
        assert p.is_relative_to(Path(sys.executable).parent) or p.is_relative_to(R/'tools') or p.is_relative_to(R/'envs/E1103_pdf')
        if p.suffix.lower() in ('.py','.pyd','.dll') and p.is_file():add(p);origins[name]=p.as_posix()
add(sys.executable)
for name in ('python3.dll','python312.dll','python313.dll','vcruntime140.dll','vcruntime140_1.dll'):
    p=Path(sys.executable).parent/name
    if p.is_file():add(p)
write('data/metadata/E1104_context_'+role+'_v1.json',dict(utc=now(),role=role,executable=sys.executable.replace('\\','/'),
      version=sys.version,files=files,module_origins=origins,selected_file_count=len(files),
      reader_module_origin=mod.__file__.replace('\\','/') if mod else None,document_callbacks=0,
      coverage='FINITE_SELECTED_FILES_NOT_ALL_TRANSITIVE_OS_CONFIG_HOST_OR_BACKEND'))
print('E1104',role,'software context captured;',len(files),'selected files; document callbacks0.')
