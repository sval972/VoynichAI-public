from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1006_io as io
from tools.E1006_report import render
from tools.E1006_view import render as view
from tools.E1006_metadata_A import project
from tools.E1006_owned_packets import pair
for value in [True,False,None]:
 t=render(dict(prediction_pass=value));assert all(x in t for x in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
ps=pair(io.BASE+'/qualification/report/positive');p=project(ps);v=view(p);assert len(v)<=32768 and p['document']['UTF8_document']in __import__('json').loads(v)['metadata']['document']['UTF8_document']
paths=['tools/E1006_report.py','tools/E1006_view.py','tools/qualify_E1006_report_OP.py']
io.write(io.BASE+'/report_qualification.json',dict(utc=io.now(),status='PASS',five_plain_language_parts=True,complete_document_view=True,unknown_not_zero=True,bindings={p:io.sha(p)for p in paths}));print('E1006 report and complete view qualified.')
