from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
def put(p,s):
 with(R/p).open('x',encoding='utf8',newline='\n')as f:f.write(s)
for stem in ['io','driver','worker','owned','capture']:
 s=(R/('tools/E1055_'+stem+'.py')).read_text(encoding='utf8').replace('E1055','E1060')
 if stem=='io':
  at=s.index('def original():');end=s.index('\ndef verify():',at)
  s=s[:at]+"def original():\n from tools.OP012_io import no_partial_backfill\n assert no_partial_backfill()\n"+s[end:]
 if stem=='driver':
  at=s.index("P1='NOT_READY_TOOL_OR_SERVICE_ERROR'if")
  end=s.index('\n',at)
  s=s[:at]+"P1='ADMITTED_DOCUMENTATION_WINDOW'if projection['view']is not None else'UNASSESSED_RETURN_CONTRACT'"+s[end:]
 if stem=='capture':s=s.replace('sole proposed-domain query intent','sole official-documentation invocation intent')
 put('tools/E1060_'+stem+'.py',s)
code=(R/'data/metadata/E1055_capture_code.js.txt').read_text(encoding='utf8').replace('E1055','E1060');start=code.index('  const args=');end=code.index('\n',start);spec=json.loads((R/'data/metadata/E1060_input_spec.json').read_text());code=code[:start]+'  const args='+json.dumps(spec['call'],separators=(',',':'))+';'+code[end:];put('data/metadata/E1060_capture_code.js.txt',code)
checks=(R/'tools/E1055_capture_V8_checks.js.txt').read_text(encoding='utf8').replace('E1055','E1060');start=checks.index('JSON.stringify({search_query:');end=checks.index('))throw',start);checks=checks[:start]+'JSON.stringify('+json.dumps(spec['call'],separators=(',',':'))+')'+checks[end:];put('tools/E1060_capture_V8_checks.js.txt',checks)
for name,call in [('freeze','from tools.E1060_lifecycle import freeze\nfreeze()'),('issue_E1060_launch','from tools.E1060_lifecycle import launch\nlaunch()'),('authorize_E1060_call','from tools.E1060_capture import authorize\nauthorize()'),('verify_E1060_capture_ready_OP','from tools.E1060_capture import ready\nready()'),('receipt_E1060_capture_OP','from tools.E1060_capture import receipt\nreceipt()'),('prepare_E1060_reading','from tools.E1060_lifecycle import prepare\nprepare()'),('record_E1060_reading','from tools.E1060_lifecycle import record\nrecord()'),('close_E1060','from tools.E1060_finish import close\nclose()')]:
 path='tools/'+('freeze_E1060'if name=='freeze'else name)+'.py';put(path,"from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\n"+call+'\n')
print('E1060 capture/process scaffolding prepared; no source call.')
