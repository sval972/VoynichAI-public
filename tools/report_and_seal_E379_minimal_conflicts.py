from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E379_preregistration.json');verify_bindings(reg['bindings'])
for t in ('E379_minimal_conflict_producer_v1','E379_minimal_conflict_independent_v1'):check_guard(t)
v=load('results/E379/v1/independent_validation.json');assert v['status']=='pass' and v['cases']==252 and not v['unresolved_audits'] and v['final_predictions']==dict(D1='PASS',D2='PASS',D3='PASS',D4='PASS')
s=load('results/E379/v1/summary.json');expected=[(17,46,9,6,3,10,6,3),(9,54,12,5,2,2,12,0),(23,40,14,10,3,18,1,13),(16,47,10,10,2,2,5,5)]
checks=[]
for view,e in zip(reg['views'],expected):
    z=s[view];rows=z['records'];c=z['certificates'];r=load('results/E379/v1/'+view+'_mask_10.json')['result']
    actual=(sum(x['count']>0 for x in rows),sum(x['count']==0 for x in rows),len(c['minimal_conflicts']),len(c['maximal_fits']),max(m.bit_count() for m in c['maximal_fits']),r['solution_count_found'],sum(m.bit_count()==2 for m in c['minimal_conflicts']),sum(m.bit_count()==3 for m in c['minimal_conflicts']))
    assert all(x['status']=='COMPLETE' for x in rows) and not c['uncertain_certificates'] and actual==e
    checks.append(dict(view=view,aggregates=list(actual)))
dump(Path('results/E379/report_aggregate_validation.json'),dict(status='pass',values=checks,not_language_ranking=True,original_fullsix_failure_unchanged=True))
report='reports/E379_NATIVE_MINIMAL_LEXICAL_CONFLICT_REPORT.md';assert all('**'+x+'.**' in Path(report).read_text(encoding='utf8') for x in ('Question','Approach','Findings','Limitations','Next step'))
bindings=dict(reg['bindings']);bindings['data/metadata/E379_preregistration.json']=sha('data/metadata/E379_preregistration.json')
note='E379 conditional fixed-family diagnosis:D1–D4PASS. All252subset cases independently joined/25fixtures/guards pass. okaiin/otaiin minimal conflict in allfour;otol/okol10/2/18/2keys. 45minimal conflicts size2–3, no fourword fit. Smaller overlaps not language scores/readings; E378fullsixFAIL unchanged. Continue independently grounded historical source/unit controls.'
print(dict(status='sealed',paths=seal('E379',report,note,['tests/test_E379_conflict_sets.py','tests/test_E378_audit_relations.py','tests/test_E376_joint_lexical_constraints.py'],'Exhaustive conditional conflict certificates under closed fixed sixsurface lexical family',bindings)))
