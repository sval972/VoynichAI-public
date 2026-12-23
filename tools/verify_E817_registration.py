from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];x=json.loads((R/'data/metadata/E817_preregistration.json').read_text(encoding='utf8'))
assert x['fixed_PDF_pages']==list(range(89,98)) and x['source_pages']==105 and x['ranges']==[[89,92],[93,97]]
for p,h in x['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
for name in ['geometry','render','observations']:assert not (R/'results/E817/v1'/name).exists()
print(json.dumps(dict(status='PASS_EARLIER_COMMITTED_REGISTRATION',registration_commit='2008d28fd',verification_after_implementation_before_source=True,registration_not_rerun=True)))
