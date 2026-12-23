"""Preserve failed fixture v1; additive deterministic synthetic chronology."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];out=R/'results/E837/source_free_failure_v1';out.mkdir(exist_ok=False)
snapshot=out/'code_snapshot';snapshot.mkdir();bindings={}
for p in sorted((R/'tools').glob('*E837*.py')):
 dest=snapshot/p.name;dest.write_bytes(p.read_bytes());bindings[dest.relative_to(R).as_posix()]=hashlib.sha256(dest.read_bytes()).hexdigest()
for p in [R/'logs/storage_resume_2026_10_03/E837_qualification_v1.log',R/'logs/storage_resume_2026_10_03/E837_qualification_v1_guard.json']:
 bindings[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
with (out/'preservation.json').open('x',encoding='utf8') as f:json.dump(dict(reason='Synthetic freeze/start UTC equality on Windows clock tick in denial case; actual source not requested',original_failure_preserved=True,actual_P0_failure=False,bindings=bindings),f,indent=2);f.write('\n')
for name in ['run_E837.py','run_E837_network_authorized.py','audit_E837.py','qualify_E837.py','qualify_E837_driver.py','E837_preflight.py','freeze_E837.py','run_E837_final.py']:
 s=(R/'tools'/name).read_text()
 s=s.replace('tools/run_E837.py','tools/run_E837_v2.py').replace('tools/audit_E837.py','tools/audit_E837_v2.py').replace('tools/qualify_E837_driver.py','tools/qualify_E837_driver_v2.py').replace('tools/qualify_E837.py','tools/qualify_E837_v2.py')
 s=s.replace('tools.run_E837 import','tools.run_E837_v2 import').replace('run_E837 as run','run_E837_v2 as run').replace('audit_E837 as audit','audit_E837_v2 as audit').replace('tools.E837_preflight import','tools.E837_preflight_v2 import')
 s=s.replace('E837_qualification_v1','E837_qualification_v2')
 if name in ['qualify_E837.py','qualify_E837_driver.py']:s=s.replace("+'/qualification'","+'/qualification_v2'").replace("+'/qualification/driver'","+'/qualification_v2/driver'").replace("+'/qualification/driver_supervisor.json'","+'/qualification_v2/driver_supervisor.json'")
 if name=='qualify_E837_driver.py':s=s.replace("dict(utc=io.now(),bindings={},runtime_files=[])","dict(utc='2000-01-01T00:00:00+00:00',bindings={},runtime_files=[],SYNTHETIC_CHRONOLOGY=True)")
 with (R/'tools'/name.replace('.py','_v2.py')).open('x',encoding='utf8') as f:f.write(s)
print('Original failed fixture/code preserved; additive E837v2 generated, no request.')
