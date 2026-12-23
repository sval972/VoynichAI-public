from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E642_preregistration.json')['bindings']);stage=sys.argv[1]
if stage in ['qualification_output','native_output']:
    kind='QUAL' if stage=='qualification_output' else 'NATIVE';check_guard('E642_COUNTER_BOUNDED_QUALIFICATION_REPLAY' if kind=='QUAL' else 'E642_COUNTER_BOUNDED_NATIVE_REPLAY');paths=[q.as_posix() for q in (Path('results/E642/v1')/kind).rglob('*') if q.is_file()]
elif stage=='qualification_readiness':
    check_guard('E642_INDEPENDENT_QUALIFICATION_CERTIFICATE_AUDIT');assert load('results/E642/v1/QUAL/independent_certificate_replay_audit.json')['all_complete'];paths=['results/E642/v1/QUAL/independent_certificate_replay_audit.json','results/E642/v1/QUAL/verified_replay_certificates.json'];verify_bindings(load('data/metadata/E642_qualification_output_freeze.json')['bindings'])
else:raise ValueError('Unsupported stage')
p=Path('data/metadata/E642_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_dependent_audit_or_replay=True,stage=stage))
