from pathlib import Path
import sys,ast,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E842_io as io
from tools.E842_preflight import preflight
reg=io.read('data/metadata/E842_preregistration.json');assert preflight(R,reg) and reg['expected_pairs']==14
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['strict_byte_stdin_path_qualified'] and q['negative_final_branches_qualified'] and len(q['actual_stage_driver_cases'])==7 and len(q['actual_stdin_process_cases'])==6 and len(q['real_owned_process_controls'])==3
for p in [io.BASE+'/run',io.BASE+'/editions',io.BASE+'/independent_audit.json']:assert not io.local(p).exists()
paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E842*.py')]+['experiments/E842_UTF8_ANNOTATION_ENCODING_PROTOCOL.md','data/metadata/E842_preregistration.json']
paths += ['logs/storage_resume_2026_10_03/'+tag+suffix for tag in ['E842_registration_v1','E842_qualification_v1'] for suffix in ['.log','_guard.json']]
paths += [p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set([Path(sys.executable),Path(io.BUNDLED)]))]
io.write('data/metadata/E842_code_freeze.json',dict(utc=io.now(),before_actual14pair_audit=True,registration_commit='ff112d39a',qualification_guard_tag='E842_qualification_v1',bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_fingerprints_not_complete_runtime_inventory=True,original_scientific_gates_not_repaired=True))
print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime),finite_cases=q['case_count'])))
