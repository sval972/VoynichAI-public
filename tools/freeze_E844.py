from pathlib import Path
import sys,ast,hashlib,json,unicodedata,decimal,fractions,_decimal,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E844_io as io
from tools.E844_preflight import validate
reg=io.read('data/metadata/E844_preregistration.json')
assert validate(reg,io.read('logs/storage_resume_2026_10_03/E844_registration_v2_guard.json'),io.read('logs/storage_resume_2026_10_03/E844_qualification_v2_guard.json'))
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification_v2.json');a=io.read(io.BASE+'/adapter_qualification_v2.json');assert q['status']==a['status']=='PASS' and q['source_free'] and a['source_free'] and q['unique_opaque_strings']==5327 and q['exhaustive_questions']==76 and len(q['actual_stage_driver_cases'])==7 and len(q['real_owned_process_controls'])==3 and q['negative_final_branches_qualified']
g=io.read('logs/storage_resume_2026_10_03/E844_adapter_qualification_v2_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
assert unicodedata.unidata_version==reg['unicode_version']=='15.1.0'
assert not io.local(io.BASE+'/run').exists() and not io.local(io.BASE+'/independent_audit.json').exists()
paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E844*.py')]+['src/corpus/arabic_electronic.py','tools/E843_io.py','experiments/E844_AUTHENTIC_INITIAL_RUN_PROTOCOL.md','data/metadata/E844_preregistration.json','data/metadata/E844_source_free_qualification_correction.json','data/metadata/E844_adapter_fixture_correction.json']
paths += ['logs/storage_resume_2026_10_03/'+tag+x for tag in ['E844_registration_v1','E844_registration_v2','E844_qualification_v1','E844_qualification_v2','E844_adapter_qualification_v1','E844_adapter_qualification_v2'] for x in ['.log','_guard.json']]
paths += [p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
files=[Path(sys.executable),Path(unicodedata.__file__),Path(decimal.__file__),Path(fractions.__file__),Path(_decimal.__file__),Path(ET.__file__)]
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/E844_code_freeze.json',dict(utc=io.now(),before_actual_selection_or_counts=True,registration_commit='953cdfa02',qualification_guard_tag='E844_qualification_v2',bindings={p:io.sha(p) for p in paths},runtime_files=runtime,Unicode_version=unicodedata.unidata_version,worker_executable=io.WORKER,bundled_not_used_for_Unicode_processing='bundled Unicode15.0.0 differs from frozen15.1.0',distinct_algorithms_shared_Python_Unicode_runtime=True,selected_fingerprints_not_full_machine_inventory=True))
print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime),finite_checks=q['case_count']+a['case_count'],stages=7,controls=3)))
