from pathlib import Path
import sys,ast,json,hashlib,importlib.metadata,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E827_io as io
q=io.read(io.BASE+'/qualification_v3.json');assert q['status']=='PASS' and len(q['real_process_cases'])==3 and len(q['actual_subprocess_stages'])==4 and q['image_decode_traps_exercised']
g=io.read('logs/storage_resume_2026_10_03/E827_qualification_v3_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
assert not io.local(io.BASE+'/production').exists() and not io.local(io.BASE+'/reference').exists()
paths=[p.relative_to(io.R).as_posix() for p in io.R.glob('tools/*E827*.py')]+['experiments/E827_WILLIS_SOURCE_SAMPLING_PROTOCOL.md','data/metadata/E827_preregistration.json','logs/storage_resume_2026_10_03/E827_qualification_v3.log','logs/storage_resume_2026_10_03/E827_qualification_v3_guard.json']
paths += [p.relative_to(io.R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
paths += ['data/metadata/E827_source_free_correction_v1.json','data/metadata/E827_transport_hardening_v2.json']
paths += ['logs/storage_resume_2026_10_03/E827_qualification_'+version+suffix for version in ['v1','v2'] for suffix in ['.log','_guard.json']]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
assert subprocess.check_output(['git','rev-parse','--verify','d431e2027^{commit}'],cwd=io.R,text=True).strip().startswith('d431e2027')
package_base=Path(io.BUNDLED).parent/'Lib/site-packages';files=[Path(sys.executable),Path(io.BUNDLED)]
for package in ['pypdf','pdfminer']:files += [p for p in (package_base/package).rglob('*') if p.is_file() and p.suffix!='.pyc']
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/E827_code_freeze.json',dict(utc=io.now(),registration_commit='d431e2027',before_actual_source_parse=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_packages_not_full_machine_inventory=True,qualified_reader_versions=dict(pypdf='6.10.0',pdfminer_six='20251230')));print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime))))
