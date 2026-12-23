from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E942_preregistration.json')
for p in r['template_paths']:
 assert sha(p)==r['bindings'][p]
 if p.endswith('E940_io.py'):continue
 text=(R/p).read_text('utf8').replace('E940','E942')
 if p.endswith('E940_headers.py'):
  text=text.replace("r'\s*application/json\s*(?:;\s*charset\s*=\s*(?:\"([A-Za-z0-9-]+)\"|([A-Za-z0-9-]+))\s*)?'","r'\s*application/pdf\s*'").replace("enc={None:'utf-8','utf-8':'utf-8'}","enc={None:None}")
 elif p.endswith('E940_headers_reference.py'):
  text=text.replace('len(parts)not in (1,2)','len(parts)!=1').replace("allowed=[(None,'utf-8'),('utf-8','utf-8')]","allowed=[(None,None)]")
 text=text.replace('application/json','application/pdf').replace('JSON_ENTITY_READY','PDF_ENTITY_READY')
 ast.parse(text);(R/p.replace('E940','E942')).open('x',encoding='utf8',newline='\n').write(text)
write('data/metadata/E942_capture_lineage.json',dict(utc=now(),templates=r['template_paths'],source_hashes={p:sha(p)for p in r['template_paths']},changed_MIME_to_PDF_and_refuse_all_charset=True,new_source_and8MiBcap_in_new_io=True,no_network=True,clarification='experiments/E942_PREIMPLEMENTATION_PROCESS_CLARIFICATION.md',clarification_SHA256=sha('experiments/E942_PREIMPLEMENTATION_PROCESS_CLARIFICATION.md')))
print('E942 PDF headers/request prospective derivation; no source request.')
