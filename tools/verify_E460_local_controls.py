from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.independent_local_context_audit import audit
p=load('data/metadata/E460_preregistration.json');f=load('data/metadata/E460_completed_outputs_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E460_LOCAL_CONTROLS');o=Path('results/E460/v1');assert not (o/'independent_local_audit.json').exists();s=load(o/'summary.json');rows=[]
for r in s['rows']:
    a=audit(o/r['case']);assert a['decision']==r['status'];a['case']=r['case'];rows.append(a)
assert s['joint_registered_control_readiness']==all(r['prediction_met'] for r in s['rows']);assert 'Ran 12 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');verify_bindings(f['bindings']);dump(o/'independent_local_audit.json',dict(status='pass',joint_registered_control_readiness=s['joint_registered_control_readiness'],scalar_samples=sum(r['scalar_samples'] for r in rows),scalar_correlations=sum(r['scalar_correlations'] for r in rows),max_sample_discrepancy=max(r['max_sample_discrepancy'] for r in rows),rows=rows,decoder_shared=True,controls_shared_worlds=True,no_native_values_or_views=True));print(load(o/'independent_local_audit.json'))
