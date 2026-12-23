from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
b={}
for p in Path('data/metadata').glob('LR099*.json'):
    d=load(p)
    if 'bindings' in d:b.update(d['bindings'])
verify_bindings(b)
for tag in ('LR099_OFFICIAL_SERVICE_DEFINITION_GET','LR099_INDEPENDENT_404_AUDIT'):check_guard(tag)
a=load('results/LR099/v1/independent_audit.json');assert a['all_complete'] and a['http_status']==404
dump(Path('results/LR099/retention_validation.json'),a)
raw=[p.as_posix() for p in Path('data/raw/external_metadata/LR099').rglob('*') if p.is_file()]
note='LR099 officialWADLcandidateGET404/0bytes completeerrorresponse audited; no definition/article/image, no generalavailabilityinference. OneGETCLOSED; LR098conditionalarticleGETunused/notready.'
print(seal('LR099','reports/LR099_OFFICIAL_API_DEFINITION_REPORT.md',note,
    raw+['src/corpus/xml_trace.py','tests/test_xml_trace.py'],
    'One exact official service-definition candidate failed404, no established article route',b))
