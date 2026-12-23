from pathlib import Path
import sys,json,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write
def put(p,t):
    if p.endswith('.py'):ast.parse(t)
    (R/p).open('x',encoding='utf8',newline='\n').write(t)
s=json.loads(json.dumps(read('data/metadata/E1083_input_spec.json')).replace('E1083','E1094'));d=read('data/metadata/E1094_query_definition.json');s.update(call=d['call_args'],role=d['role'])
write('data/metadata/E1094_input_spec.json',s)
for stem in ['driver','owned','capture','selector_A','selector_B']:
    put('tools/E1094_'+stem+'.py',(R/('tools/E1083_'+stem+'.py')).read_text().replace('E1083','E1094'))
old=json.dumps(read('data/metadata/E1083_input_spec.json')['call'],separators=(',',':'));new=json.dumps(s['call'],separators=(',',':'))
for source,dest in [('data/metadata/E1083_capture_code.js.txt','data/metadata/E1094_capture_code.js.txt'),('tools/E1083_capture_V8_checks.js.txt','tools/E1094_capture_V8_checks.js.txt')]:
    t=(R/source).read_text();assert t.count(old)==1;put(dest,t.replace(old,new).replace('E1083','E1094'))
print('E1094 new fixed-query spec/two whole encoders/process/capture code created; no owned runs/source calls.')
