from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];x=json.loads((R/'data/metadata/E815_preregistration.json').read_text(encoding='utf8'))
assert x['fixed_PDF_pages']==list(range(1,9))+list(range(98,106)) and x['expected_page_count']==105 and x['identity_single_opening_leaf_only']
for p,h in x['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
for name in ['geometry','render','observations']:assert not (R/'results/E815/v1'/name).exists()
print(json.dumps(dict(status='PASS_EARLIER_COMMITTED_REGISTRATION',registration_commit='118b92147',verification_after_implementation_before_source=True,registration_not_rerun=True)))
