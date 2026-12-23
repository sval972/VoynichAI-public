from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
def put(name,text):
    with(R/name).open('x',encoding='utf8',newline='\n')as f:f.write(text)
def transform(text):
    return text.replace('E1075','E1076').replace('8192','24576').replace('BiosecurID','Characterie').replace('biosecurid','characterie').replace('uam.es','folger.edu').replace('UAM.ES','FOLGER.EDU')
for stem in ['io','driver','worker','owned','capture','selector_A','selector_B','lifecycle','assessment']:
    text=transform((R/('tools/E1075_'+stem+'.py')).read_text())
    if stem=='assessment':
        needle="re.search('characterie',u.path,re.I|re.ASCII)";assert text.count(needle)==1;text=text.replace(needle,"u.path not in ['', '/']")
    put('tools/E1076_'+stem+'.py',text)
old=json.dumps(json.loads((R/'data/metadata/E1075_input_spec.json').read_text())['call'],separators=(',',':'));new=json.dumps(json.loads((R/'data/metadata/E1076_input_spec.json').read_text())['call'],separators=(',',':'))
for source,dest in [('data/metadata/E1075_capture_code.js.txt','data/metadata/E1076_capture_code.js.txt'),('tools/E1075_capture_V8_checks.js.txt','tools/E1076_capture_V8_checks.js.txt')]:
    text=(R/source).read_text();assert text.count(old)==1;put(dest,text.replace(old,new).replace('E1075','E1076'))
text=transform((R/'tools/qualify_E1075.py').read_text());needle="elif kind=='wrong_path':v['selected_URL']='https://owned.folger.edu/other/'";assert text.count(needle)==1;text=text.replace(needle,"elif kind=='wrong_path':v['selected_URL']='https://owned.folger.edu/'")
# Explicit positive catalogue-ID path under the new prospective nonroot rule.
at=text.index("for kind in ['missing_URL'")
text=text[:at]+'''record_url='https://catalog.folger.edu/record/12345';record=dict(positive,selected_URL=record_url)
assert assess(record,anchor+' '+record_url)['primary']is True;checks+=1
'''+text[at:]
put('tools/qualify_E1076.py',text)
for name,module,call in [('freeze_E1076','lifecycle','freeze'),('issue_E1076_launch','lifecycle','launch'),('authorize_E1076_call','capture','authorize'),('verify_E1076_capture_ready_OP','capture','ready'),('receipt_E1076_capture_OP','capture','receipt'),('prepare_E1076_reading','lifecycle','prepare'),('record_E1076_reading','lifecycle','record')]:
    put('tools/'+name+'.py','from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1076_'+module+' import '+call+'\n'+call+'()\n')
print('E1076 fresh historical-work locator code/wholecap/nonroot-ID rule and owned controls created before query.')
