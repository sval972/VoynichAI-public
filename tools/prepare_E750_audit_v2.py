from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
source=Path('tools/audit_E750_paper.py');target=Path('tools/audit_E750_paper_v2.py');assert not target.exists();text=source.read_text(encoding='utf8')
old="selections=[load('results/'+e+'/v1/selection_receipt.json') for e in ('E735','E745','E749')];assert len({s['group_id'] for s in selections})==3 and selections[-1]['excluded_groups']==sorted(s['group_id'] for s in selections[:2])"
new="selections=[load('results/'+e+'/v1/selection_receipt.json') for e in ('E735','E745','E749')];s0,s1,s2=selections;assert s0['case']==s1['excluded_case']==0 and len(s1['excluded_groups'])==1;groupids=s1['excluded_groups']+[s1['group_id'],s2['group_id']];assert len(set(groupids))==3 and s2['excluded_groups']==sorted(groupids[:2])"
changes=[(old,new),("'source annotations are uncertain'","'source word annotations are uncertain'"),("check_guard('E750_INTERNAL_V016_BUILD');","verify_bindings(load('data/metadata/E750_audit_code_freeze_v2.json')['bindings']);check_guard('E750_INTERNAL_V016_BUILD');")]
for old,new in changes:assert text.count(old)==1;text=text.replace(old,new)
target.write_text(text,encoding='utf8');dump(Path('data/metadata/E750_audit_v2_amendment.json'),dict(utc=datetime.now(timezone.utc).isoformat(),reason='V1 assumed missing group_id in older E735 receipt. Use E745 independently audited whole-case0 exclusion metadata without reading ciphertext/reference/source bodies. Correct required phrase to actual word-annotation wording. No manuscript/data/display/source change.',source_sha256=sha(source),derived_sha256=sha(target),changes=[dict(old=a,new=b) for a,b in changes],prior_failure_preserved=True))
paths=[target.as_posix(),'tools/prepare_E750_audit_v2.py','data/metadata/E750_audit_v2_amendment.json'];dump(Path('data/metadata/E750_audit_code_freeze_v2.json'),dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
