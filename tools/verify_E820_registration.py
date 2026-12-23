from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];x=json.loads((R/'data/metadata/E820_preregistration.json').read_text(encoding='utf8'))
assert x['fixed_PDF_pages']==list(range(9,21)) and x['source_pages']==105 and x['ranges']==[[9,14],[15,20]]
for p,h in x['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
for name in ['geometry','render','observations']:assert not (R/'results/E820/v1'/name).exists()
print(json.dumps(dict(status='PASS_EARLIER_COMMITTED_REGISTRATION',registration_commit='2a7ce614e',verification_after_implementation_before_source=True,registration_not_rerun=True)))
