from pathlib import Path,PurePosixPath
from datetime import datetime,timezone
import sys,zipfile,stat,csv,io,base64,hashlib,ast,importlib.util,ctypes,struct,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E747_source_freeze.json')['bindings']);verify_bindings(load('data/metadata/E747_inspection_code_freeze_v2.json')['bindings']);check_guard('E747_EXACT_PACKAGE_ACQUISITION')
reg=load('data/metadata/E747_preregistration.json');wheel=Path('data/raw/external_methods/E747')/reg['wheel_name'];out=Path('results/E747/v1/inspection_v2');site=Path('envs/E747_sat_site_v2');docs=Path('literature/raw/E747/v2')
assert not out.exists() and not site.exists() and not docs.exists();out.mkdir();site.mkdir(parents=True);docs.mkdir(parents=True)
assert sha(wheel)==reg['wheel_sha256'];manifest=[];bodies={}
with zipfile.ZipFile(wheel) as z:
    infos=z.infolist();seen=set()
    for entry in infos:
        name=entry.orig_filename;p=PurePosixPath(name);assert name==entry.filename and '\\' not in name and not p.is_absolute() and ':' not in name and '\0' not in name and all(part not in ('','.','..') for part in name.split('/')) and name.casefold() not in seen and not entry.is_dir();seen.add(name.casefold())
        assert stat.S_IFMT(entry.external_attr>>16)!=stat.S_IFLNK and entry.file_size<=16777216
        assert not any(part.endswith('.data') for part in p.parts) or name.startswith('python_sat-1.9.dev5.data/scripts/')
        body=z.read(entry);assert len(body)==entry.file_size;bodies[name]=body;manifest.append(dict(path=name,bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),crc32=entry.CRC))
    assert sum(len(b) for b in bodies.values())<67108864
recordname=next(n for n in bodies if n.endswith('.dist-info/RECORD'));records=list(csv.reader(io.StringIO(bodies[recordname].decode('utf8'))));assert len(records)==len(bodies) and {r[0] for r in records}==set(bodies)
for name,digest,size in records:
    if name==recordname:assert digest==size=='';continue
    assert digest.startswith('sha256=') and int(size)==len(bodies[name]) and base64.urlsafe_b64encode(hashlib.sha256(bodies[name]).digest()).decode().rstrip('=')==digest.split('=',1)[1]
wheelmeta=next(bodies[n].decode('utf8') for n in bodies if n.endswith('.dist-info/WHEEL'));assert 'Tag: cp313-cp313-win_amd64' in wheelmeta and 'Root-Is-Purelib: false' in wheelmeta
metadata=next(bodies[n].decode('utf8') for n in bodies if n.endswith('.dist-info/METADATA'));assert 'Name: python-sat' in metadata.splitlines() and 'Version: 1.9.dev5' in metadata.splitlines()
licenses=[n for n in bodies if 'license' in n.lower() or 'copying' in n.lower() or 'notice' in n.lower()];assert licenses and all(len(bodies[n])<=262144 for n in licenses)
for name in [n for n in bodies if n.endswith(('/WHEEL','/METADATA'))]+licenses:
    dest=docs/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(bodies[name])
source=bodies['pysat/solvers.py'].decode('utf8');tree=ast.parse(source);lines=source.splitlines();selected=[];execution=[]
methods={'__init__','new','delete','solve_limited','interrupt','clear_interrupt','get_model','get_proof'}
for cls in tree.body:
    if isinstance(cls,ast.ClassDef) and cls.name in ('Solver','Glucose4'):
        for method in cls.body:
            if isinstance(method,(ast.FunctionDef,ast.AsyncFunctionDef)) and method.name in methods:
                selected.append(dict(class_name=cls.name,method=method.name,start=method.lineno,end=method.end_lineno,text='\n'.join(lines[method.lineno-1:method.end_lineno])))
                clone=ast.FunctionDef(name=method.name,args=method.args,body=[n for n in method.body if not (isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str))],decorator_list=[],returns=method.returns,type_comment=None);ast.fix_missing_locations(clone);execution.append(dict(class_name=cls.name,method=method.name,code=ast.unparse(clone)))
assert len(selected)==16
dump(docs/'selected_API_sections.json',selected);dump(docs/'selected_API_execution.json',execution);dump(docs/'imports.json',[ast.unparse(n) for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom))])
for name,body in bodies.items():
    dest=site/name;assert dest.resolve().is_relative_to(site.resolve());dest.parent.mkdir(parents=True,exist_ok=True);assert not dest.exists();dest.write_bytes(body)
memory=ctypes.create_string_buffer(64);struct.pack_into('I',memory,0,64);memory_ok=bool(ctypes.windll.kernel32.GlobalMemoryStatusEx(memory));hardware=dict(memory_query_ok=memory_ok,total_memory_bytes=struct.unpack_from('Q',memory,8)[0],available_memory_bytes=struct.unpack_from('Q',memory,16)[0],disk_free_bytes=shutil.disk_usage('.').free,six_present=importlib.util.find_spec('six') is not None)
dump(out/'host_resources.json',hardware);dump(out/'wheel_manifest.json',manifest)
receipt=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,wheel_sha256=sha(wheel),payloads=len(bodies),payload_bytes=sum(map(len,bodies.values())),record_rows=len(records),license_paths=licenses,license_text_bytes=sum(len(bodies[n]) for n in licenses),selected_methods=16,source_imported=False,site=site.as_posix(),requires_dist=[line for line in metadata.splitlines() if line.startswith('Requires-Dist:')],source_commit_unknown=True)
dump(out/'summary.json',receipt)
paths=[p.as_posix() for root in (out,site,docs) for p in root.rglob('*') if p.is_file()];dump(Path('data/metadata/E747_installation_freeze_v2.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_import_qualification=True,bindings={p:sha(p) for p in paths}));print(receipt);print(hardware)
