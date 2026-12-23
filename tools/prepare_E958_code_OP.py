from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E958_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
names=['E956_clock.py','authorize_E956_call.py','issue_E956_launch_permit.py','prepare_E956_reading.py','record_E956_reading.py','E956_worker.py','E956_io.py','E956_driver.py','final_E956.py','E956_actual_driver_entry.py','qualify_E956_outer.py','freeze_E956.py','prepare_E956_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_text('utf8').replace('E956','E958')
 if name=='qualify_E956_outer.py':s=s.replace('https://zenodo.org/records/12345','https://www.e-rara.ch/zut/content/titleinfo/12345')
 if name=='freeze_E956.py':s=s.replace('close_web_locator_scope_OP_v3.py','close_web_locator_scope_OP_v4.py')
 if name=='record_E956_reading.py':s=s.replace('no remainder or page opened','no remainder read and no separate record/PDF/image open request')
 ast.parse(s);(R/'tools'/name.replace('E956','E958')).open('x',encoding='utf8').write(s)
for name in ['E946_contract.py','E946_reference.py','qualify_E946.py']:
 s=(R/'tools'/name).read_text('utf8').replace('E946','E958');ast.parse(s);(R/'tools'/name.replace('E946','E958')).open('x',encoding='utf8').write(s)
s=(R/'tools/build_E956_OP.py').read_text('utf8').replace('E956','E958');s=s.replace("q='\"HORAE\" \"manuscripts\"',domains=['zenodo.org']","q='\"Bacon\" \"De augmentis\"',domains=['e-rara.ch']");assert 'HORAE'not in s;ast.parse(s);(R/'tools/build_E958_OP.py').open('x',encoding='utf8').write(s)
s=(R/'tools/close_web_locator_scope_OP_v3.py').read_text('utf8').replace("['E953','E956']","['E953','E956','E958']").replace('close_web_locator_scope_OP_v3.py','close_web_locator_scope_OP_v4.py');ast.parse(s);(R/'tools/close_web_locator_scope_OP_v4.py').open('x',encoding='utf8').write(s)
(R/'tools/close_E958.py').open('x',encoding='utf8').write("from pathlib import Path\nimport sys,runpy\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R));sys.argv=['tools/close_web_locator_scope_OP_v4.py','E958'];runpy.run_path(str(R/sys.argv[0]),run_name='__main__')\n")
s=(R/'data/metadata/E956_capture_code.js.txt').read_text('utf8').replace('E956','E958');a=s.index('const args=');b=s.index(';',a);s=s[:a]+'const args='+json.dumps(read('data/metadata/E958_tool_plan.json')['calls'][0],separators=(',',':'))+s[b:];(R/'data/metadata/E958_capture_code.js.txt').open('x',encoding='utf8').write(s)
write('data/metadata/E958_version_lineage.json',dict(utc=now(),old_versions_preserved=True,unchanged_E946_literal_selectors_and_qualified_cases=True,E956_exact_outer_preexisting_config_preserved=True,closure_nested_parent_receipt_check_for_E958=True,original_code_bindings={f'tools/{n}':sha(f'tools/{n}')for n in names+['E946_contract.py','E946_reference.py','qualify_E946.py','build_E956_OP.py','close_web_locator_scope_OP_v3.py']},no_source_query=True));print('E958 fresh scope implementation prepared from preserved qualified templates.')
