from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1005_io as io
from tools.E1005_report import render
from tools.E1005_view import render as view
cases=['positive','negative','unavailable','contract','complete empty source','A_failure','B_ledger_mutation','both ledger caps']
for name in cases:
 a=io.read(io.BASE+'/qualification/process/'+name+'_audit.json');s=render(a);assert len(view(a['projection'],a['P0'],a['P1']))<=4096;assert all(t in s for t in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','not the file-size metadata','does not verify blob'])
 if a['projection']is None or a['projection']['inventory']is None:assert 'question is unassessed'in s and 'No source node count'in s
io.write(io.BASE+'/report_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,unknown_not_empty=True,size_blob_format_and_native_limits_explicit=True,bindings={p:io.sha(p)for p in ['tools/E1005_report.py','tools/E1005_view.py','tools/qualify_E1005_report_OP.py']}));print('E1005 plain-language and positive/false/empty/unknown/fault report branches PASS.')
