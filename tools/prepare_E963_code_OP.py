from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E963_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
names=['E958_clock.py','authorize_E958_call.py','issue_E958_launch_permit.py','prepare_E958_reading.py','record_E958_reading.py','E958_worker.py','E958_io.py','E958_driver.py','E958_contract.py','E958_reference.py','final_E958.py','E958_actual_driver_entry.py','qualify_E958.py','qualify_E958_outer.py','freeze_E958.py','build_E958_OP.py','prepare_E958_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('E958','E963')
 if name=='build_E958_OP.py':s=s.replace('"Bacon" "De augmentis"','"Selenus" "Cryptomenytices"')
 if name=='freeze_E958.py':s=s.replace('close_web_locator_scope_OP_v4.py','close_web_locator_scope_OP_v6.py')
 if name=='qualify_E958.py':
  s=s.replace("  fresh.append(name)","  fresh.append(name)")
  needle=' fresh.append(name)';assert needle in s;s=s.replace(needle," from tools.E963_outcome import checked_projection\n checked_projection(a,e,call)\n bad=copy.deepcopy(a);bad['P1']='WRONG_CLOSURE_CLASS'\n try:checked_projection(bad,e,call)\n except AssertionError:pass\n else:raise AssertionError('forged closure class accepted')\n fresh.append(name)")
 ast.parse(s);(R/'tools'/name.replace('E958','E963')).open('xb').write(s.encode())
s=(R/'tools/E961_outcome.py').read_bytes().decode().replace('E961','E963');ast.parse(s);(R/'tools/E963_outcome.py').open('xb').write(s.encode())
s=(R/'tools/close_web_locator_scope_OP_v5.py').read_bytes().decode().replace('close_web_locator_scope_OP_v5.py','close_web_locator_scope_OP_v6.py');s=s.replace("if scope=='E961':\n from tools.E961_outcome import checked_projection","if scope in ['E961','E963']:\n checked_projection=importlib.import_module('tools.'+scope+'_outcome').checked_projection");s=s.replace("['E953','E956','E958','E961']","['E953','E956','E958','E961','E963']");ast.parse(s);(R/'tools/close_web_locator_scope_OP_v6.py').open('xb').write(s.encode())
(R/'tools/close_E963.py').open('xb').write(b"from pathlib import Path\nimport sys,runpy\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R));sys.argv=['tools/close_web_locator_scope_OP_v6.py','E963'];runpy.run_path(str(R/sys.argv[0]),run_name='__main__')\n")
s=(R/'data/metadata/E958_capture_code.js.txt').read_bytes().decode().replace('E958','E963');a=s.index('const args=');b=s.index(';',a);s=s[:a]+'const args='+json.dumps(read('data/metadata/E963_tool_plan.json')['calls'][0],separators=(',',':'))+s[b:];(R/'data/metadata/E963_capture_code.js.txt').open('xb').write(s.encode())
write('data/metadata/E963_version_lineage.json',dict(utc=now(),old_versions_preserved=True,unchanged_e_rara_literal_grammar_and_manual_selector=True,new_query_only_no_source_semantic_gate=True,closed_branch_stop_preserved=True,complete_outcome_classifier_owned_controls=True,template_bindings={'tools/'+n:sha('tools/'+n)for n in names+['E961_outcome.py','close_web_locator_scope_OP_v5.py']},no_query=True));print('E963 unchanged source-free locator framework with pure closure-class controls prepared.')
