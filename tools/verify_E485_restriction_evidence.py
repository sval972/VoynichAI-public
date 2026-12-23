from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E485_output_binding_v1.json')['bindings'])
cases=load('results/E485/v1/cases.json');receipts=load('results/E485/v1/receipts.json');assert len(receipts)==2 and all(r['kind']=='metadata' for r in receipts)
evidence=[]
for c,r in zip(cases,receipts):
 info=load(r['raw_path']);assert c['status']=='NOT_READY' and c['error']['message']=='Full source restricted'
 assert info['@id']==c['selection']['service']['@id'] and [info['width'],info['height']]==c['selection']['image_dimensions']
 constraints=[d for d in info['profile'] if isinstance(d,dict)];assert len(constraints)==1
 d=constraints[0];assert d['maxWidth']==d['maxHeight']==4000 and info['width']>4000 and info['height']>4000
 evidence.append(dict(case=c['case'],full_dimensions=[info['width'],info['height']],maxWidth=4000,maxHeight=4000,both_dimensions_exceed=True,image_request_skipped=True))
dump(Path('results/E485/v1/independent_restriction_evidence.json'),dict(status='pass',cases=evidence,outcome_informed_supplement_to_original_frozen_audit=True,no_core_code_changed=True))
