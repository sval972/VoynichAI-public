from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E941_preregistration.json')
for p in r['template_paths']:
 assert sha(p)==r['bindings'][p];text=(R/p).read_text('utf8').replace('E938','E941');dest=p.replace('E938','E941')
 if p.endswith('.py'):ast.parse(text)
 (R/dest).open('x',encoding='utf8',newline='\n').write(text)
p='data/metadata/E938_capture_helpers.js.txt';assert sha(p)==r['bindings'][p];(R/p.replace('E938','E941')).open('x',encoding='utf8',newline='\n').write((R/p).read_text('utf8').replace('E938','E941'))
write('data/metadata/E941_implementation_lineage.json',dict(utc=now(),template_paths=r['template_paths'],source_hashes={p:sha(p)for p in r['template_paths']},unchanged_selector_capture_driver_and_reading_criteria=True,only_scope_names_and_new_tool_plan_changed=True,no_network=True))
print('E941 new scope code copied from frozen E938; scientific rules unchanged, no query.')
