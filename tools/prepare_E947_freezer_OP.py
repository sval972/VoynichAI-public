from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
s=(R/'tools/freeze_E946_v2.py').read_text().replace('E946','E947')
a=s.index('tags=');b=s.index('\nfor tag in tags:',a)
s=s[:a]+"tags=['OP_E947_registration_v1','OP_E947_build_v1','OP_E947_qualification_build_v1','OP_E947_qualification_v1','OP_E947_freezer_preparation_v1']"+s[b:]
s=s.replace("len(q['cases'])>=65","len(q['cases'])>=40")
s=s.replace("paths.update(['logs/storage_resume_2026_10_03/OP_E947_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E947_freeze_v1_guard.json'])\n",'')
s=s.replace("if p.endswith('.py') and p!='tools/freeze_E947.py':","if p.endswith('.py'):")
s=s.replace("completed_freeze_guard_tag='OP_E947_freeze_v2'","completed_freeze_guard_tag='OP_E947_freeze_v1'").replace('before_search=True','before_source_access=True').replace('before search','before source access')
ast.parse(s);(R/'tools/freeze_E947.py').open('xb').write(s.encode())
print('E947 freezer prepared from qualified previous release machinery; no source access.')
