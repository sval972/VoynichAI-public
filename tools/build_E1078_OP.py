from pathlib import Path
import json,ast
R=Path(__file__).resolve().parents[1]
def put(name,text):
    with(R/name).open('x',encoding='utf8',newline='\n')as f:f.write(text)
for stem in ['io','driver','worker','owned','capture','selector_A','selector_B','lifecycle']:
    text=(R/('tools/E1077_'+stem+'.py')).read_text().replace('E1077','E1078');put('tools/E1078_'+stem+'.py',text)
old=json.dumps(json.loads((R/'data/metadata/E1077_input_spec.json').read_text())['call'],separators=(',',':'));new=json.dumps(json.loads((R/'data/metadata/E1078_input_spec.json').read_text())['call'],separators=(',',':'))
for source,dest in [('data/metadata/E1077_capture_code.js.txt','data/metadata/E1078_capture_code.js.txt'),('tools/E1077_capture_V8_checks.js.txt','tools/E1078_capture_V8_checks.js.txt')]:
    text=(R/source).read_text();assert text.count(old)==1;put(dest,text.replace(old,new).replace('E1077','E1078'))
text=(R/'tools/qualify_E1077.py').read_text().replace('E1077','E1078');a=text.index('from tools.E1078_assessment import');b=text.index('# Exercise whole-view byte identity',a)
text=text[:a]+"from tools.E1078_owned_assertion_checks import run as assertion_checks\nchecks+=assertion_checks()\n"+text[b:];ast.parse(text);put('tools/qualify_E1078.py',text)
for name,module,call in [('freeze_E1078','lifecycle','freeze'),('issue_E1078_launch','lifecycle','launch'),('authorize_E1078_call','capture','authorize'),('verify_E1078_capture_ready_OP','capture','ready'),('receipt_E1078_capture_OP','capture','receipt'),('prepare_E1078_reading','lifecycle','prepare'),('record_E1078_reading','lifecycle','record')]:
    put('tools/'+name+'.py','from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1078_'+module+' import '+call+'\n'+call+'()\n')
print('E1078 fresh catalogue windows/capture/dual assertion mechanics/independent encoders/owned controls created; no source.')
