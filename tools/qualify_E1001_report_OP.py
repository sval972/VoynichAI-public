from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1001_io as io
from tools.E1001_report import render
cases=['complete','A_censor','B_failure','A_projection']
for name in cases:
 a=io.read(io.BASE+'/qualification/process/'+name+'_audit.json');s=render(a)
 assert all(x in s for x in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','not natural-language frequency','No\nlanguage, cipher family, key, meaning or decipherment'])
 if a['projection']is None:assert 'UNKNOWN'in s and 'No final counts'in s and 'Exact distinct-string counts at length41:'not in s
 else:assert 'both 289'in s
io.write(io.BASE+'/report_qualification.json',dict(utc=io.now(),status='PASS',owned_complete_censor_partial_disagreement_branches=cases,all_five_plain_language_parts=True,no_unknown_as_zero=True,bindings={p:io.sha(p)for p in ['tools/E1001_report.py','tools/qualify_E1001_report_OP.py']}));print('E1001 plain-language and null/complete report branches PASS.')
