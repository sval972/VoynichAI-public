"""Verify the earlier committed registration; does not rerun or retimestamp it."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1]
x=json.loads((R/'data/metadata/E809_preregistration.json').read_text())
assert x['fixed_PDF_pages']==list(range(33,46)) and x['ranges']==[[33,38],[39,45]]
for p,h in x['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
for name in ['geometry','render','observations']:assert not (R/'results/E809/v1'/name).exists()
print(json.dumps(dict(status='PASS_EARLIER_REGISTRATION_BINDINGS',original_registration_utc=x['utc'],registration_commit='0e7907e21',verification_after_implementation_before_source=True,registration_not_rerun=True)))
