"""Prepare only new E1085 owned qualifiers and lifecycle entry points."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1085_io as io

def put(p,t):io.local(p).open('x',encoding='utf8',newline='\n').write(t)

for action,fn in [('freeze','freeze'),('launch','launch'),('origin','origin'),('source','source'),('final','actual'),('prepare','prepare'),('record','record')]:
    put('tools/run_E1085_'+action+'_OP.py',"from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1085_lifecycle import "+fn+'\n'+fn+'()\n')
put('tools/close_E1085.py',"from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1085_finish import close\nclose()\n")
put('tools/checkpoint_E1085_OP.py',io.local('tools/checkpoint_E1084_OP.py').read_text().replace('E1084','E1085').replace("'298'","'299'"))
text=io.local('tools/qualify_E1084_context.py').read_text().replace('E1084','E1085');put('tools/qualify_E1085_context.py',text)
text=io.local('tools/qualify_E1084_acquisition_OP.py').read_text().replace('E1084','E1085').replace("[b'text/html',b'text/html; charset=utf-8',b'TEXT/HTML; charset=\"UTF-8\"']","[b'application/pdf']")
text=text.replace('valid_HTML_MIME_forms=3','valid_PDF_MIME_forms=1').replace("('header_pairs',[('Content-Type','text/html; charset=latin1')])","('header_pairs',[('Content-Type','application/pdf; x=y')])").replace("('header_pairs',[('Content-Type','text/html; charset=utf8')])","('header_pairs',[('Content-Type','application/pdf; charset=utf8')])").replace("('header_pairs',[('Content-Type','text/html; charset=utf-8; x=y')])","('header_pairs',[('Content-Type','application/pdf; charset=utf-8; x=y')])")
put('tools/qualify_E1085_acquisition_OP.py',text)
text=io.local('tools/qualify_E1084_response_cleanup.py').read_text().replace('E1084','E1085').replace('text/html','application/pdf').replace("'OP_E1085_qualification_v1","'OP_E1085_transport_qualification_v1")
text=text.replace("(b'Content-Type: application/pdf\\r\\n',b'AB',False),(b'Content-Type: application/pdf\\r\\n',b'AB',False)","(b'Content-Type: application/pdf\\r\\n',b'AB',False),(b'Content-Type: application/json\\r\\n',b'AB',False)")
put('tools/qualify_E1085_response_cleanup.py',text)
old=io.local('tools/qualify_E1069.py').read_text();body=old[old.index('class Sock:'):old.index('check(len(io.render')].replace('image/jpeg','application/pdf').replace('2097153','8388609')
header="from pathlib import Path\nimport sys,json,copy,io as bytesio,http.client,unittest.mock as mock\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools import E1085_io as io\nfrom tools import E1085_transport as tr\nroot=io.BASE+'/qualification/transport_v1';io.local(root).mkdir(parents=True,exist_ok=False);s=io.read(io.SPEC);checks=0\ndef check(v):\n global checks\n assert v;checks+=1\n"
tail="\npaths=['tools/qualify_E1085_transport_OP.py','tools/E1085_transport.py','tools/E1085_io.py','src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py',io.SPEC]\nio.write('data/metadata/E1085_transport_qualification_v1.json',dict(utc=io.now(),status='PASS',checks=checks,new_source_GETs=0,bindings={p:io.sha(p)for p in paths}));print('E1085 owned header/zero-read/stream/deadline/disk/whole-receipt qualification PASS; zero source GETs.')\n"
put('tools/qualify_E1085_transport_OP.py',header+body+tail)
print('E1085 prospective completion entrypoints and owned qualifiers prepared; no source operation.')
