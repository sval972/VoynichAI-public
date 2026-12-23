from pathlib import Path,PurePosixPath
from datetime import datetime,timezone
import sys,urllib.request,urllib.error,urllib.parse,zipfile,hashlib,subprocess,os,platform,ctypes
from ctypes import wintypes
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E582_preregistration.json');verify_bindings(p['bindings']);selection=load('data/metadata/E582_selected_wheel.json');verify_bindings(selection['bindings']);check_guard('E582_PINNED_PACKAGE_METADATA');assert platform.machine().lower() in ['amd64','x86_64'] and sys.maxsize>2**32
root=Path.cwd().resolve();env=root/'environments/E582_z3_5_1_0';env.mkdir(parents=True,exist_ok=False);wheels=env/'wheels';wheels.mkdir();wheel=wheels/selection['filename'];out=root/'results/E582/v1';request=urllib.request.Request(selection['url'],headers={'User-Agent':'VoynichAI-research/1.0'})
try:response=urllib.request.urlopen(request,timeout=60)
except urllib.error.HTTPError as error:response=error
with response:
    status=response.status;final=response.url;headers=dict(response.headers.items());body=response.read(selection['size']+1)
wheel.write_bytes(body);dump(out/'wheel_receipt.json',dict(requested_url=selection['url'],final_url=final,status=status,headers=headers,bytes=len(body),sha256=sha(wheel),path=wheel.relative_to(root).as_posix()));assert status==200 and urllib.parse.urlsplit(final).hostname=='files.pythonhosted.org' and len(body)==selection['size'] and sha(wheel)==selection['sha256']
members=[]
with zipfile.ZipFile(wheel) as archive:
    assert archive.testzip() is None;assert sum(info.file_size for info in archive.infolist())<=300*1024*1024
    for info in archive.infolist():
        path=PurePosixPath(info.filename);assert not path.is_absolute() and '..' not in path.parts and '\\' not in info.filename
        if not info.is_dir():members.append(dict(name=info.filename,bytes=info.file_size,crc=info.CRC,sha256=hashlib.sha256(archive.read(info)).hexdigest()))
dump(out/'wheel_members.json',members);target=env/'site-packages';assert not target.exists();args=[sys.executable,'-m','pip','install','--no-deps','--no-index','--no-compile','--disable-pip-version-check','--cache-dir',str(root/'cache/E582_pip'),'--target',str(target),str(wheel)];process=subprocess.run(args,capture_output=True,timeout=120);(out/'pip.stdout.txt').write_bytes(process.stdout);(out/'pip.stderr.txt').write_bytes(process.stderr);assert process.returncode==0
sys.path.insert(0,str(target));import z3
assert Path(z3.__file__).resolve().is_relative_to(target) and z3.get_version_string().startswith('5.1.0');alphabet=z3.Plus(z3.Union(z3.Re('0'),z3.Re('1')));x=z3.String('E582_x');y=z3.String('E582_y');solver=z3.Solver();solver.set(timeout=1000,rlimit=1000000);solver.add(z3.InRe(x,alphabet),z3.Length(x)<=2);status1=str(solver.check());value=solver.model().eval(x,model_completion=True).as_string();assert status1=='sat' and 1<=len(value)<=2 and set(value)<=set('01');solver.push();solver.add(x=='0',x=='1');status2=str(solver.check());assert status2=='unsat';solver.pop();status3=str(solver.check());assert status3=='sat';solver.push();solver.add(x=='2');status4=str(solver.check());assert status4=='unsat';solver.pop();solver.push();solver.add(z3.Distinct(x,y),x=='0',y=='0');status5=str(solver.check());assert status5=='unsat';solver.pop()
resolve_module=ctypes.windll.kernel32.GetModuleFileNameW;resolve_module.argtypes=[wintypes.HMODULE,wintypes.LPWSTR,wintypes.DWORD];resolve_module.restype=wintypes.DWORD;native_paths=[]
for library in vars(z3.z3core).values():
    if isinstance(library,ctypes.CDLL):
        buffer=ctypes.create_unicode_buffer(32768);assert resolve_module(library._handle,buffer,32768)>0;native=Path(buffer.value).resolve();assert native.is_relative_to(target.resolve());native_paths.append(native.relative_to(root).as_posix())
assert native_paths;dump(out/'loaded_native_paths.json',dict(paths=sorted(set(native_paths)),OS_module_handle_paths=True,all_inside_project_target=True))
limited=z3.Solver();limited.set(timeout=1000,rlimit=1);limited.add(z3.InRe(x,alphabet),z3.InRe(y,alphabet),z3.Length(x)>=1,z3.Length(y)>=1,x!=y);limited_status=str(limited.check());limited_reason=limited.reason_unknown() if limited_status=='unknown' else None
inventory={s.relative_to(root).as_posix():sha(s) for s in target.rglob('*') if s.is_file()};dump(out/'installed_files.json',inventory);dump(out/'controlled_smoke.json',dict(status='PASS',version=z3.get_version_string(),version_tuple=z3.get_version(),module_path=Path(z3.__file__).relative_to(root).as_posix(),target=target.relative_to(root).as_posix(),python=sys.executable,platform=platform.machine(),sat_value=value,outcomes=[status1,status2,status3,status4,status5],resource_limited_status=limited_status,resource_limited_reason=limited_reason,solver_path_is_dependency_only=True,no_corpus_or_inverse_model_use=True));print(dict(status='PASS',version=z3.get_version_string(),files=len(inventory),resource_limited_status=limited_status))
