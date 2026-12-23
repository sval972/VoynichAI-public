"""Preserve failed reference adaptation; additive modules and source-free rerun."""
from pathlib import Path
import json,hashlib,re
R=Path(__file__).resolve().parents[1];out=R/'results/E839/source_free_failure_v1';out.mkdir(exist_ok=False);snap=out/'code_snapshot';snap.mkdir();bindings={}
names=['E839_io','E839_contract','E839_reference','E839_geometry','E839_render_process','E839_identity','E839_identity_reference','E839_preflight','audit_E839','run_E839_geometry','run_E839_geometry_audit','run_E839_pre_view','run_E839_final','prepare_E839_next_view','render_E839','record_E839_observation','qualify_E839','qualify_E839_driver','freeze_E839','E839_printed','E839_printed_reference','decide_E839','qualify_E839_extra']
for name in names+['build_E839_pipeline']:
 p=R/'tools'/str(name+'.py');dest=snap/p.name;dest.write_bytes(p.read_bytes());bindings[dest.relative_to(R).as_posix()]=hashlib.sha256(dest.read_bytes()).hexdigest()
for suffix in ['.log','_guard.json']:
 p=R/'logs/storage_resume_2026_10_03'/str('E839_qualification_v1'+suffix);bindings[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
with (out/'preservation.json').open('x',encoding='utf8') as f:json.dump(dict(reason='Global renderer timeout substitution accidentally changed reference mathematical rotation modulo180 to90; generator truth check failed before source parsing',actual_source_parse_render_views=0,actual_P0_failure=False,bindings=bindings),f,indent=2);f.write('\n')
for name in names:
 s=(R/'tools'/str(name+'.py')).read_text()
 for old in sorted(names,key=len,reverse=True):s=re.sub(r'\b'+re.escape(old)+r'\b',old+'_v2',s)
 s=s.replace('E839_qualification_v1','E839_qualification_v2')
 if name=='E839_reference':s=s.replace('if r%90:w,h=h,w','if r%180:w,h=h,w')
 if name in ['qualify_E839','qualify_E839_driver']:
  s=s.replace("+'/qualification'","+'/qualification_v2'").replace("+'/qualification/driver'","+'/qualification_v2/driver'").replace("+'/qualification/driver_supervisor.json'","+'/qualification_v2/driver_supervisor.json'").replace("OUT='results/E839/v1/qualification'","OUT='results/E839/v1/qualification_v2'").replace('results/E839/v1/qualification/cap_files','results/E839/v1/qualification_v2/cap_files')
 if name=='E839_io':s=s.replace('def verify():','def verify():\n    reg=read("data/metadata/E839_preregistration.json");assert sha(reg["source_path"])==reg["source_sha256"],"source changed before stage"')
 with (R/'tools'/str(name+'_v2.py')).open('x',encoding='utf8') as f:f.write(s)
print('E839 original failed reference/code preserved; additive v2 generated, no source access.')
