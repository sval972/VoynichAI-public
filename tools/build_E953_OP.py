from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert read('data/metadata/E953_preregistration.json')['before_implementation_or_search']
names=['E950_clock.py','authorize_E950_call.py','issue_E950_launch_permit.py','prepare_E950_reading.py','record_E950_reading.py','E950_worker.py','E950_io.py','E950_driver.py']
for name in names:
 s=(R/'tools'/name).read_text('utf8').replace('E950','E953');ast.parse(s);(R/'tools'/name.replace('E950','E953')).open('x',encoding='utf8').write(s)
for name in ['E931_contract.py','E931_reference.py']:
 s=(R/'tools'/name).read_text('utf8').replace('E931','E953');ast.parse(s);(R/'tools'/name.replace('E931','E953')).open('x',encoding='utf8').write(s)
s=(R/'tools/qualify_E931_v2.py').read_text('utf8').replace('E931','E953');ast.parse(s);(R/'tools/qualify_E953.py').open('x',encoding='utf8').write(s)
s=(R/'data/metadata/E950_capture_code.js.txt').read_text('utf8').replace('E950','E953');a=s.index('const args=');b=s.index(';',a);s=s[:a]+'const args='+json.dumps(read('data/metadata/E953_tool_plan.json')['calls'][0],separators=(',',':'))+s[b:];(R/'data/metadata/E953_capture_code.js.txt').open('x',encoding='utf8').write(s)
write('data/metadata/E953_version_lineage.json',dict(utc=now(),old_versions_preserved=True,source_free_selector_same_as_E931=True,qualified_v2_fixture_expectation_not_failed_v1=True,old_code_bindings={f'tools/{n}':sha(f'tools/{n}')for n in names+['E931_contract.py','E931_reference.py','qualify_E931_v2.py']},new_final_outer_preexisting_config_no_rewrite=True))
write('data/metadata/E953_pre_registration_failure.json',dict(utc=now(),original='tools/register_E953.py',original_SHA256=sha('tools/register_E953.py'),guard='OP_E953_registration_v1',returncode=1,cause='Incorrect proposed E931 report filename; assert before metadata, preregistration or index writes. Original retained.',new_version='tools/register_E953_v2.py',new_version_SHA256=sha('tools/register_E953_v2.py'),only_correction='E931 report filename and self-binding; same protocol/query',not_actual_source_P0_partial=True))
print('E953 independent unchanged ARK selectors and qualified v2 fixture lineage created; no source query.')
