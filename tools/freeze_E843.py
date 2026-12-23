from pathlib import Path
import sys,ast,json,hashlib,decimal,fractions,_decimal
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E843_io as io
from tools.E843_preflight import preflight
reg=io.read('data/metadata/E843_preregistration.json');assert preflight(R,reg) and reg['alphabet_sizes']==[26,47] and reg['run_length']==8 and reg['expected_cells']==14
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['actual26_47_grid_not_run'] and q['exhaustive_questions']==217 and q['unique_enumerated_opaque_words']==59560 and len(q['actual_stage_driver_cases'])==7 and len(q['real_owned_process_controls'])==3 and q['negative_final_branches_qualified']
extra=io.read(io.BASE+'/assessment_qualification.json');assert extra['status']=='PASS' and len(extra['cases'])==6 and extra['no_actual26_47_probability_grid_computed']
eg=io.read('logs/storage_resume_2026_10_03/E843_assessment_qualification_v1_guard.json');assert eg['worker_returncode']==0 and not eg['stop_reason'] and not eg['storage_events']
for p in [io.BASE+'/run',io.BASE+'/independent_audit.json']:assert not io.local(p).exists()
paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E843*.py')]+['experiments/E843_UNIFORM_RARE_RUN_AUDIT_PROTOCOL.md','experiments/E843_PRECISION_IMPLEMENTATION_ADDENDUM.md','data/metadata/E843_preregistration.json']
paths += ['logs/storage_resume_2026_10_03/'+tag+suffix for tag in ['E843_registration_v1','E843_qualification_v1'] for suffix in ['.log','_guard.json']]
paths += ['logs/storage_resume_2026_10_03/E843_assessment_qualification_v1'+suffix for suffix in ['.log','_guard.json']]
paths += [p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
files=[Path(sys.executable),Path(io.BUNDLED),Path(decimal.__file__),Path(fractions.__file__),Path(_decimal.__file__)]
for parent in [Path(sys.executable).parent,Path(io.BUNDLED).parent]:
 for rel in ['DLLs/_decimal.pyd','Lib/decimal.py','Lib/fractions.py']:
  p=parent/rel
  if p.is_file():files.append(p)
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/E843_code_freeze.json',dict(utc=io.now(),before_actual14cell_grid=True,registration_commit='5eb564a93',qualification_guard_tag='E843_qualification_v1',bindings={p:io.sha(p) for p in paths},runtime_files=runtime,producer_output_precision=100,producer_guard_precision_rule='120+(r-1)*len(str(m))',reference_interval_precision=90,selected_fingerprints_not_full_runtime_inventory=True,no_native_or_source_body_access=True))
print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime),finite_cases=q['case_count'],exhaustive_questions=217)))
