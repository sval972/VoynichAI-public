from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert not(R/'data/metadata/E971_preregistration.json').exists();assert read('logs/storage_resume_2026_10_03/OP_E971_registration_v1_guard.json')['worker_returncode']==1
s=(R/'tools/register_E971.py').read_bytes().decode().replace("write(problem,dict(","assert read(problem)==dict(",1);s=s.replace("for j,k in enumerate(['k0','k1'])]))","for j,k in enumerate(['k0','k1'])])",1).replace("'E966_control_worker.py',",'')
s=s.replace("paths=review+[proto,problem,'tools/register_E971.py'","paths=review+[proto,problem,'tools/register_E971_v2.py','tools/register_E971.py','data/metadata/E971_registration_revision.json','logs/storage_resume_2026_10_03/OP_E971_registration_v1.log','logs/storage_resume_2026_10_03/OP_E971_registration_v1_guard.json'")
s=s.replace('before_implementation_or_actual_evaluation=True,','before_implementation_or_actual_evaluation=True,completed_registration_guard_tag="OP_E971_registration_v2",')
ast.parse(s);(R/'tools/register_E971_v2.py').open('xb').write(s.encode());write('data/metadata/E971_registration_revision.json',dict(utc=now(),original_guard_returncode=1,cause='Guessed E966_control_worker.py does not exist. Initial registration created only owned problem, not preregistration or index updates.',owned_problem_reused_unchanged_SHA256=sha('data/metadata/E971_problem.json'),new_registration_script='tools/register_E971_v2.py',source_or_scientific_evaluation_started=False,no_original_guard_overwrite=True))
print('Prospective E971 registration v2 removes absent template, reuses unchanged owned problem; original failure retained.')
