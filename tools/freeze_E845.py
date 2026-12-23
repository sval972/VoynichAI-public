from pathlib import Path
import sys,hashlib,ast,json,unicodedata,xml.parsers.expat as ex,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E845_io as io
from tools.E845_preflight import validate
reg=io.read('data/metadata/E845_preregistration.json');assert len(reg['locations'])==4 and reg['context_each_side']==10 and reg['max_tokens']==120 and reg['max_display_scalars']==8192
assert validate(reg,io.read('logs/storage_resume_2026_10_03/E845_registration_v1_guard.json'),io.read('logs/storage_resume_2026_10_03/E845_qualification_v1_guard.json'))
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['negative_final_branches_qualified'] and len(q['actual_staged_cases'])==7 and len(q['actual_recorder_cases'])==5 and len(q['real_owned_process_controls'])==3
assert unicodedata.unidata_version=='15.1.0'
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/independent_audit.json']:assert not io.local(p).exists()
paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E845*.py')]+['tools/E844_io.py','tools/E844_reference.py','tools/E843_io.py','data/metadata/E845_preregistration.json','experiments/E845_FIXED_RUN_CONTEXT_PROTOCOL.md']
paths += ['logs/storage_resume_2026_10_03/'+t+x for t in ['E845_registration_v1','E845_qualification_v1'] for x in ['.log','_guard.json']]
paths += [p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
files=[Path(sys.executable),Path(unicodedata.__file__),Path(ex.__file__),Path(ET.__file__)]
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/E845_code_freeze.json',dict(utc=io.now(),before_real_context_creation_or_display=True,registration_commit='9b07420ab',bindings={p:io.sha(p) for p in paths},runtime_files=runtime,qualification_guard_tag='E845_qualification_v1',selected_runtime_fingerprints_not_full_machine_inventory=True,shared_XML_Expat_engine_and_Unicode_not_external_review=True))
print(json.dumps(dict(files=len(paths),runtime=len(runtime),checks=q['case_count'],stages=7,recorders=5)))
