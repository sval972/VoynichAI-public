"""Local template preparation before checked-stage manifest; no source operation."""
from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E956_preregistration.json');assert r['before_implementation_or_search']
for p,h in r['bindings'].items():assert sha(p)==h,p
names=['E953_clock.py','authorize_E953_call.py','issue_E953_launch_permit.py','prepare_E953_reading.py','record_E953_reading.py','E953_worker.py','E953_io.py','E953_driver.py','final_E953.py','E953_actual_driver_entry.py','qualify_E953_outer.py']
for name in names:
 s=(R/'tools'/name).read_text('utf8').replace('E953','E956')
 if name=='qualify_E953_outer.py':s=s.replace('https://catalogue.bnf.fr/ark:/12148/cb123x','https://zenodo.org/records/12345')
 ast.parse(s);(R/'tools'/name.replace('E953','E956')).open('x',encoding='utf8').write(s)
for name in ['E949_contract.py','E949_reference.py','qualify_E949.py']:
 s=(R/'tools'/name).read_text('utf8').replace('E949','E956');ast.parse(s);(R/'tools'/name.replace('E949','E956')).open('x',encoding='utf8').write(s)
s=(R/'data/metadata/E953_capture_code.js.txt').read_text('utf8').replace('E953','E956');a=s.index('const args=');b=s.index(';',a);s=s[:a]+'const args='+json.dumps(read('data/metadata/E956_tool_plan.json')['calls'][0],separators=(',',':'))+s[b:];(R/'data/metadata/E956_capture_code.js.txt').open('x',encoding='utf8').write(s)
s=(R/'tools/close_web_locator_scope_OP_v2.py').read_text('utf8').replace("if scope=='E953':","if scope in ['E953','E956']:").replace("else:assert scope=='E953'and label=='registration'","else:assert scope in ['E953','E956']and label=='registration'").replace('tools/close_web_locator_scope_OP_v2.py','tools/close_web_locator_scope_OP_v3.py');ast.parse(s);(R/'tools/close_web_locator_scope_OP_v3.py').open('x',encoding='utf8').write(s)
(R/'tools/close_E956.py').open('x',encoding='utf8').write("from pathlib import Path\nimport sys,runpy\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R));sys.argv=['tools/close_web_locator_scope_OP_v3.py','E956'];runpy.run_path(str(R/sys.argv[0]),run_name='__main__')\n")
s=(R/'tools/freeze_E954.py').read_text('utf8').replace('E954','E956')
s=s.replace("tags=['OP_E956_registration_v1'", "tags=['OP_E956_code_preparation_v1','OP_E956_stage_preparation_v1','OP_E956_registration_v1'")
s=s.replace("paths={io.BASE+'/final_config.json'}", "paths={'tools/close_web_locator_scope_OP_v3.py',io.BASE+'/final_config.json'}")
needle="for p in paths:\n if p.endswith('.py')"
addition="for tag in tags:\n folder=io.local('logs/stage_dispatch/'+tag)\n if folder.is_dir():paths.update(p.relative_to(R).as_posix()for p in folder.iterdir()if p.is_file())\n"
assert needle in s;s=s.replace(needle,addition+needle);ast.parse(s);(R/'tools/freeze_E956.py').open('x',encoding='utf8').write(s)
write('data/metadata/E956_version_lineage.json',dict(utc=now(),old_versions_preserved=True,unchanged_E949_Zenodo_selectors_and_qualified_cases=True,E953_exact_outer_preexisting_config_preserved=True,closure_nested_parent_receipt_check_for_E956=True,missing_original_registration_lint_receipt_not_fabricated=True,old_code_bindings={f'tools/{n}':sha(f'tools/{n}')for n in names+['E949_contract.py','E949_reference.py','qualify_E949.py','freeze_E954.py','close_web_locator_scope_OP_v2.py']},no_query=True))
print('E956 local code preparation complete; original templates untouched, no source query.')
