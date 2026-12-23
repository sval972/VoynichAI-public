from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1003_io as io
from tools.E1003_report import render
from tools.E1003_view import render as view
cases=['positive','negative','unavailable','contract','A_failure','B_disagreement']
for name in cases:
 a=io.read(io.BASE+'/qualification/process/'+name+'_audit.json');s=render(a);v=view(a['projection'],a['P0'],a['P1']);assert len(v)<=4096
 assert all(k in s for k in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','does not\nretroactively pin','not permission or a legal','not an empty repository'])if a['prediction_pass']is None else all(k in s for k in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','provider metadata assertions'])
 if a['prediction_pass']is None:assert 'joint identity/reference question is unassessed'in s
io.write(io.BASE+'/report_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,null_not_zero=True,no_provider_or_rights_or_file_or_native_truth_claim=True,bindings={p:io.sha(p)for p in ['tools/E1003_report.py','tools/E1003_view.py','tools/qualify_E1003_report_OP.py']}));print('E1003 plain-language, bounded view and positive/negative/unknown/report branches PASS.')
