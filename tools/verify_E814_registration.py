"""Binding verification of earlier committed registration, not registration replay."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1]
x=json.loads((R/'data/metadata/E814_preregistration.json').read_text(encoding='utf8'))
for p,h in x['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
c=json.loads((R/'data/metadata/E814_protocol_correction_v2.json').read_text(encoding='utf8'))
assert hashlib.sha256((R/c['original_protocol']).read_bytes()).hexdigest()==c['original_protocol_sha256']
assert hashlib.sha256((R/c['superseding_protocol']).read_bytes()).hexdigest()==c['superseding_protocol_sha256']
assert x['expected_size']==67216752 and x['PDF_byte_cap']==83886080 and x['metadata_imagecount']==105
assert not (R/'data/raw/external_methods/E814').exists()
print(json.dumps(dict(status='PASS_COMMITTED_REGISTRATION_BINDINGS',registration_commit='761b4906e',verification_after_implementation_before_source=True,no_request=True)))
