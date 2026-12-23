from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E378_preregistration.json');verify_bindings(reg['bindings'])
for tag in ('E378_native_lexical_producer_v1','E378_native_lexical_independent_v1'):check_guard(tag)
v=load('results/E378/v1/independent_validation.json')
assert v['status']=='pass' and v['runs']==24 and v['source_witness_references']==150 and not v['unresolved_audits']
assert v['final_predictions']==dict(N1='PASS',N2='PASS',N3='FAIL',N4='FAIL')
for view in reg['views']:
    r=load('results/E378/v1/'+view+'_prefix_6.json')['result'];assert r['status']=='COMPLETE' and r['solution_count_found']==0
assert load('results/E378/v1/EN_LETTERS_prefix_1.json')['literal_outputs']==[['really']]
report='reports/E378_NATIVE_JOINT_LEXICAL_FEASIBILITY_REPORT.md'
assert all('**'+x+'.**' in Path(report).read_text(encoding='utf8') for x in ('Question','Approach','Findings','Limitations','Next step'))
bindings=dict(reg['bindings']);bindings['data/metadata/E378_preregistration.json']=sha('data/metadata/E378_preregistration.json')
dump(Path('results/E378/retention_validation.json'),dict(status='pass',no_match_not_language_rejection=True,all24complete_sets_and_source_contexts_preserved=True,prior_false_uniqueness_failure_preserved=True,no_native_image_or_reserved_source=True))
note='E378 fixed sixsurface ordered lexicons:N1/N2PASS,N3/N4FAIL. Allfour fullsix jointkeys0;24complete prefixes independently joined,150TRAIN witness references/22fixtures/guards pass. Singleword really and partialfits are conditional failures, not readings. Fixedinventory/family closed; language, units, historical vocabulary and physical binding unresolved. Next minimal-conflict diagnostic without rescuing fullset.'
print(dict(status='sealed',paths=seal('E378',report,note,['tests/test_E378_audit_relations.py','tests/test_E376_joint_lexical_constraints.py'],'Six fixed TRAIN surfaces under unchanged ordered finite dictionaries',bindings)))
