from pathlib import Path
import sys,json,hashlib,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E799_io import *
q=read('results/E799/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and q['case_count']==128 and q['all_owned_children_ended']
g=read('logs/storage_resume_2026_10_03/E799_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
assert not local(RAW).exists() and not local(BASE).exists()
runtime='results/E799/v1/runtime';local(runtime).mkdir(exist_ok=False)
x=owned([BUNDLED,'-X','utf8','-c','import sys,json,pypdf,PIL; print(json.dumps(dict(python=sys.version,pypdf=pypdf.__version__,Pillow=PIL.__version__)))'],runtime+'/versions',30);write(runtime+'/versions_supervisor.json',x);assert x['returncode']==0 and not x['timeout']
for name,exe in [('pdfinfo',PDFINFO),('pdftoppm',RENDERER)]:
    x=owned([exe,'-v'],runtime+'/'+name,30);write(runtime+'/'+name+'_supervisor.json',x);assert x['returncode']==0 and not x['timeout']
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E799*.py')]+['experiments/E799_PRE_DATA_BYTE_AND_PROCESS_NOTE.md','data/metadata/E799_preregistration.json','tools/E798_reference.py','tools/E790_reference.py','tools/E789_reference.py','tools/E781_reference.py']
paths+=[p.relative_to(R).as_posix() for p in local('results/E799/v1').rglob('*') if p.is_file()]
paths+=['logs/storage_resume_2026_10_03/E799_qualification_v1.log','logs/storage_resume_2026_10_03/E799_qualification_v1_guard.json']
for p in paths:
    if p.endswith('.py'):ast.parse(local(p).read_text(encoding='utf8'),filename=p)
files=[Path(sys.executable),Path(BUNDLED),Path(PDFINFO),Path(RENDERER)]
site=Path(BUNDLED).parent/'Lib/site-packages'
for package in ['pypdf','PIL']:
    files += [p for p in (site/package).rglob('*') if p.is_file() and p.suffix in ['.py','.pyd','.dll']]
files += list(Path(PDFINFO).parent.glob('*.dll'))
runtime_files=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
write('data/metadata/E799_code_freeze.json',dict(utc=now(),before_GET=True,registration_commit='70e1b9a75',bindings={p:sha(p) for p in paths},runtime_files=runtime_files,existing_runtimes_read_only=True,finite_qualification_not_universal_proof=True))
print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime_files),before_GET=True)))
