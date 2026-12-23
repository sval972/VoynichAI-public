from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
old='data/metadata/E779_exposure_log.json';x=json.loads((R/old).read_text());a=json.loads((R/'results/E779/v1/challenge_correction_audit_v2.json').read_text())
assert a['P1']=='NOT_READY_CLIENT_CHALLENGE' and 'PARTIAL' in a['P0'] and x['admitted_HTML'] and x['metadata_parsed'] and x['ordinary_GET_attempts']==1
x.update(utc=datetime.now(timezone.utc).isoformat(),supersedes_interpretation_only=old,old_exposure_sha256=hashlib.sha256((R/old).read_bytes()).hexdigest(),admitted_HTML=False,retained_HTML_transfer_complete=True,actual_response_role='CLIENT_CHALLENGE',metadata_parsed=True,metadata_parse_was_protocol_false_positive=True,article_metadata_or_rule_body_admitted=False,corrected_P0=a['P0'],corrected_P1=a['P1'],correction_audit_sha256=hashlib.sha256((R/'results/E779/v1/challenge_correction_audit_v2.json').read_bytes()).hexdigest(),old_versions_unchanged=True)
with (R/'data/metadata/E779_exposure_log_v2.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print('Additive E779 exposure interpretation corrected; originaltrueflag preserved as frozen falsepositive')
