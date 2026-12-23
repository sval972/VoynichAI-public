from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1004_io as io
from tools.E1004_report import render
from tools.E1004_view import render as view
cases=['positive','negative','unavailable','contract','A_failure','B_disagreement']
for name in cases:
 a=io.read(io.BASE+'/qualification/process/'+name+'_audit.json');s=render(a);assert len(view(a['projection'],a['P0'],a['P1']))<=4096
 assert all(t in s for t in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','not a cryptographic verification','not pin E1002'])
 if a['prediction_pass']is None:assert 'question is unassessed'in s and 'not an empty commit'in s
io.write(io.BASE+'/report_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,null_not_zero=True,no_tree_file_author_or_native_verification_claim=True,bindings={p:io.sha(p)for p in ['tools/E1004_report.py','tools/E1004_view.py','tools/qualify_E1004_report_OP.py']}));print('E1004 plain-language/null/complete metadata report and bounded views PASS.')
