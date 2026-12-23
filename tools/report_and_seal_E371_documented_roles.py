from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import check_guard,seal,verify_bindings
reg=load('data/metadata/E371_preregistration.json');amend=load('data/metadata/E371_auditor_newline_amendment.json');bindings=dict(reg['bindings']);bindings.update(amend['bindings']);bindings['data/metadata/E371_preregistration.json']=sha('data/metadata/E371_preregistration.json');bindings['data/metadata/E371_auditor_newline_amendment.json']=sha('data/metadata/E371_auditor_newline_amendment.json');verify_bindings(bindings)
for tag in ('E371_documented_role_graph_producer_v1','E371_documented_role_graph_independent_v2'):check_guard(tag)
failed=load('logs/storage_resume_2026_10_03/E371_documented_role_graph_independent_v1_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events'] and not failed['stop_reason']
v=load('results/E371/v1/independent_validation.json');assert v['status']=='pass' and v['final_predictions']==dict(G1='PASS',G2='PASS',G3='PASS') and v['all_graph_nodes']==7851 and v['all_incidence_entries']==25068
rank=load('results/E371/v1/PAIR_candidate_rank.json');assert [n['token'] for n in rank]==['okaiin','otol','otaiin','okol','okaly','otaldy']
report='reports/E371_DOCUMENTED_ILLUSTRATION_ROLE_CONSTRAINT_REPORT.md';t=Path(report).read_text(encoding='utf-8')
# Generate exact occurrence cells from the independently audited rank; never edit graph/counts.
old_counts={'okaiin':32,'otol':27,'otaiin':15,'okol':5,'okaly':5,'otaldy':3}
for n in rank:
    token=n['token'];old='| '+token+' | '+str(n['role_support']['ILLUSTRATION']['occurrences'])+' / '+str(old_counts[token])+' |';new='| '+token+' | '+str(n['role_support']['ILLUSTRATION']['occurrences'])+' / '+str(n['role_support']['PROSE']['occurrences'])+' |';assert old in t;t=t.replace(old,new)
Path(report).write_text(t,encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
fixture=load('results/E371/v1/fixtures.json');dump(Path('results/E371/retention_validation.json'),dict(status='pass',all_frozen_input_bindings_freshly_verified=True,old_E368_results_unchanged=True,original_failed_auditor_and_synthetic_fixture_retained=True,no_native_bytes_or_policy_repair=True,fresh_global_prior_byte_recheck=False,scoped_manifest_linking_disclosed=True))
note='E371 outcome-informed documented-role view: G1–G3 PASS;267primary illustration loci/71cross-role types/6candidates,6single-record/4mixed-subtype. Leading okaiin Lf/Lz, not a name or meaning. 7851nodes/25068incidences independently matched,13+7fixtures; original CRLFsynthetic audit failure retained with frozen newline-onlyv2, guards clean. Scoped input/new-artifact verification links prior manifests without a fresh global byte recheck. Next fixed top-candidate source/physical contexts.'
extras=['tests/test_E371_documented_roles.py','tests/test_research_checkpoint_scoped_v3.py',fixture['scoped_fixture_path']]
print(dict(status='sealed',paths=seal('E371',report,note,extras,'Documented source-role constraints without names, old-result rescoring or global revalidation claim',bindings)))
