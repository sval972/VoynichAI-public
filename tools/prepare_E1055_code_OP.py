from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
def put(name,s):
 p=R/name;p.parent.mkdir(parents=True,exist_ok=True);p.open('x',encoding='utf8',newline='\n').write(s)
for name in ['E1052_io.py','E1052_worker.py','E1052_driver.py','E1052_capture.py','E1052_owned.py','E1052_lifecycle.py','authorize_E1052_call.py','freeze_E1052.py','issue_E1052_launch.py','prepare_E1052_reading.py','record_E1052_reading.py','receipt_E1052_capture_OP.py','verify_E1052_capture_ready_OP.py','close_E1052.py']:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E1052','E1055')
 if name=='E1052_io.py':s=s.replace(' prior()',' prior()\n from tools.E1053_partial_preservation import check\n assert check()',1)
 if name=='E1052_owned.py':s=s.replace('https://unipen.org/format','https://zenodo.org/records/123')
 if name=='E1052_driver.py':s=s.replace('max(0,path.stat().st_size//2)','max(0,path.stat().st_size-len(os.linesep.encode())-1)')
 if name=='E1052_lifecycle.py':
  s=s.replace('capture_qualification_v2.json','capture_qualification_v1.json').replace('proposed pen-state documentation literal locator only.','independent-reader annotation literal record locator only.').replace('No provider identity, physical-state semantics, data role or native reading established.','No reader independence, boundary definition, data role or native reading established.')
 put('tools/'+name.replace('E1052','E1055'),s)
for role in ['A','B']:
 s=(R/('tools/E1052_selector_'+role+'.py')).read_text(encoding='utf8')
 if role=='A':
  start=s.index('PATTERN=');end=s.index('\n',start)
  s=s[:start]+'''PATTERN=re.compile(r'(?<![^\\s"\\x27()\\[\\]{}<>`,])https://zenodo\\.org/records/[1-9][0-9]{0,11}(?=$|[\\s"\\x27()\\[\\]{}<>`,])')'''+s[end:]
 else:
  s=s.replace("['unipen.org','www.unipen.org']","['zenodo.org']")
  start=s.index('  start=hostend+1');end=s.index('  uri=window[first:end]',start)
  s=s[:start]+'''  start=hostend+1
  if not window.startswith('records/',start):continue
  start+=len('records/')
  if start>=len(window)or window[start]not in '123456789':continue
  end=start
  while end<len(window)and window[end]in '0123456789':end+=1
  if end-start>12 or(end<len(window)and not(window[end].isspace()or window[end]in delimiters))or(end==len(window)and tail):continue
'''+s[end:]
 put('tools/E1055_selector_'+role+'.py',s)
for old,new in [('data/metadata/E1052_capture_code.js.txt','data/metadata/E1055_capture_code.js.txt'),('tools/E1052_capture_V8_checks.js.txt','tools/E1055_capture_V8_checks.js.txt')]:
 s=(R/old).read_text(encoding='utf8').replace('E1052','E1055').replace('site:unipen.org ".PEN_DOWN" ".PEN_UP"','"handwriting" "inter-annotator" "segmentation"').replace('https://unipen.org/format','https://zenodo.org/records/123').replace('unipen.org','zenodo.org')
 assert 'PEN_DOWN'not in s and 'unipen.org'not in s;put(new,s)
print('E1055 unfrozen preparation copied owned framework; strict record grammar and query changed before qualification.')
