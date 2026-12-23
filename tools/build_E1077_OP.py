from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
def put(name,text):
    with(R/name).open('x',encoding='utf8',newline='\n')as f:f.write(text)
def transform(text):
    return text.replace('E1076','E1077').replace('Characterie','Jane Segar').replace('characterie','jane-segar').replace('folger.edu','bl.uk').replace('FOLGER.EDU','BL.UK')
for stem in ['io','driver','worker','owned','capture','selector_A','selector_B','lifecycle','assessment']:
    text=transform((R/('tools/E1076_'+stem+'.py')).read_text());put('tools/E1077_'+stem+'.py',text)
old=json.dumps(json.loads((R/'data/metadata/E1076_input_spec.json').read_text())['call'],separators=(',',':'));new=json.dumps(json.loads((R/'data/metadata/E1077_input_spec.json').read_text())['call'],separators=(',',':'))
for source,dest in [('data/metadata/E1076_capture_code.js.txt','data/metadata/E1077_capture_code.js.txt'),('tools/E1076_capture_V8_checks.js.txt','tools/E1077_capture_V8_checks.js.txt')]:
    text=(R/source).read_text();assert text.count(old)==1;put(dest,text.replace(old,new).replace('E1076','E1077'))
put('tools/qualify_E1077.py',transform((R/'tools/qualify_E1076.py').read_text()))
for name,module,call in [('freeze_E1077','lifecycle','freeze'),('issue_E1077_launch','lifecycle','launch'),('authorize_E1077_call','capture','authorize'),('verify_E1077_capture_ready_OP','capture','ready'),('receipt_E1077_capture_OP','capture','receipt'),('prepare_E1077_reading','lifecycle','prepare'),('record_E1077_reading','lifecycle','record')]:
    put('tools/'+name+'.py','from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1077_'+module+' import '+call+'\n'+call+'()\n')
print('E1077 fresh named-manuscript locator code/typed capture/wholewindow/owned controls created; no query.')
