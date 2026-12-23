from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
def put(name,text):
    with(R/name).open('x',encoding='utf8',newline='\n')as f:f.write(text)
def transform(text):
    return text.replace('E1072','E1075').replace('49152','8192').replace('HOMUS','BiosecurID').replace('homus','biosecurid').replace('ua.es','uam.es').replace('UA.ES','UAM.ES')
for stem in ['io','driver','worker','owned','capture','selector_A','selector_B','lifecycle','assessment']:
    text=transform((R/('tools/E1072_'+stem+'.py')).read_text())
    if stem=='io':
        a=text.index('def original():');b=text.index('def verify():',a)
        text=text[:a]+'''def original():
 from tools.E1074_partial_preservation import check
 assert check()

'''+text[b:]
    if stem=='lifecycle':text=text.replace("'tools/OP012_io.py'","'tools/OP012_io.py','tools/E1074_partial_preservation.py'")
    put('tools/E1075_'+stem+'.py',text)
old=json.dumps(json.loads((R/'data/metadata/E1072_input_spec.json').read_text())['call'],separators=(',',':'));new=json.dumps(json.loads((R/'data/metadata/E1075_input_spec.json').read_text())['call'],separators=(',',':'))
for source,dest in [('data/metadata/E1072_capture_code.js.txt','data/metadata/E1075_capture_code.js.txt'),('tools/E1072_capture_V8_checks.js.txt','tools/E1075_capture_V8_checks.js.txt')]:
    text=(R/source).read_text();assert text.count(old)==1;text=text.replace(old,new).replace('E1072','E1075');put(dest,text)
put('tools/qualify_E1075.py',transform((R/'tools/qualify_E1072.py').read_text()))
for name,module,call in [('freeze_E1075','lifecycle','freeze'),('issue_E1075_launch','lifecycle','launch'),('authorize_E1075_call','capture','authorize'),('verify_E1075_capture_ready_OP','capture','ready'),('receipt_E1075_capture_OP','capture','receipt'),('prepare_E1075_reading','lifecycle','prepare'),('record_E1075_reading','lifecycle','record')]:
    put('tools/'+name+'.py','from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1075_'+module+' import '+call+'\n'+call+'()\n')
print('E1075 fresh small-whole-window capture/independent encoders/owned fixtures/literal candidate gates created; no source call.')
