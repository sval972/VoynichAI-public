from pathlib import Path
import sys,json,hashlib,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E800_io as io
q=io.read('results/E800/v1/qualification_v3.json');assert q['status']=='PASS' and q['no_network'] and len(q['actual_synthetic_worker_entity_final_drivers'])==8 and len(q['actual_owned_process_cases'])==3
for version,rc in [('v1',1),('v2',0),('v3',0)]:
    g=io.read('logs/storage_resume_2026_10_03/E800_qualification_'+version+'_guard.json');assert g['worker_returncode']==rc and not g['storage_events'] and not g['stop_reason']
assert not io.local(io.BASE).exists() and not io.local(io.RAW).exists()
for version in ['v2','v3']:
    x=io.read('data/metadata/E800_pre_data_'+('qualification_correction_v2' if version=='v2' else 'guard_wiring_v3')+'.json')
    for p,row in x['original_files'].items():assert io.sha(row['archive'])==row['sha256']
runtime='results/E800/v1/runtime';io.local(runtime).mkdir(exist_ok=False)
for name,command in [('python_versions',[io.BUNDLED,'-X','utf8','-c','import sys,json,pypdf;print(json.dumps(dict(python=sys.version,pypdf=pypdf.__version__)))']),('pdfinfo',[io.PDFINFO,'-v'])]:
    x=io.owned(command,runtime+'/'+name,30);io.write(runtime+'/'+name+'_supervisor.json',x);assert x['child_ended'] and not x['timeout'] and x['returncode']==0
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E800*.py')]+[p.relative_to(R).as_posix() for p in R.glob('experiments/E800*') if p.is_file()]+[p.relative_to(R).as_posix() for p in R.glob('data/metadata/E800*') if p.is_file()]
paths+=[p.relative_to(R).as_posix() for p in io.local('results/E800/v1').rglob('*') if p.is_file()]
for folder in ['logs/code_archives/E800_before_qualification_v2','logs/code_archives/E800_before_qualification_v3']:
    paths += [p.relative_to(R).as_posix() for p in io.local(folder).glob('*') if p.is_file()]
for version in ['v1','v2','v3']:
    for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/E800_qualification_'+version+suffix)
for p in paths:
    if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
files=[Path(sys.executable),Path(io.BUNDLED),Path(io.PDFINFO)]+[p for p in (Path(io.BUNDLED).parent/'Lib/site-packages/pypdf').rglob('*') if p.is_file() and p.suffix in ['.py','.pyd','.dll']]+list(Path(io.PDFINFO).parent.glob('*.dll'))
runtime_files=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/E800_code_freeze.json',dict(utc=io.now(),before_GET=True,registration_commit='c60ccd281',qualified_version='v3',bindings={p:io.sha(p) for p in paths},runtime_files=runtime_files,selected_runtime_fingerprints_not_machine_inventory=True,source_free_v1_failure_and_v2_v3_corrections_preserved=True,no_page_or_text_reading=True))
print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime_files),before_GET=True,qualified_version='v3')))
