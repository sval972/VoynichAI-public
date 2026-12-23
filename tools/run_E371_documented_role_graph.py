from pathlib import Path
import sys,json,gzip,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E371_documented_roles import entries,graph,rank,cohort_summary
import tests.test_research_checkpoint_scoped_v3 as scoped_tests
reg=load('data/metadata/E371_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
suite=unittest.defaultTestLoader.discover('tests',pattern='test_E371_documented_roles.py');scientific=unittest.TextTestRunner().run(suite);assert scientific.wasSuccessful() and scientific.testsRun==13
scoped=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromModule(scoped_tests));assert scoped.wasSuccessful() and scoped.testsRun==7
R=Path('results/E371/v1');assert not R.exists();R.mkdir(parents=True)
dump(R/'fixtures.json',dict(scientific_tests=13,scoped_seal_tests=7,failures=0,errors=0,scientific_source_sha256=sha('tests/test_E371_documented_roles.py'),scoped_source_sha256=sha('tests/test_research_checkpoint_scoped_v3.py'),scoped_fixture_path=scoped_tests.Check.rel,scoped_fixture_sha256=sha(scoped_tests.Check.rel)))
def gz(p):
    with gzip.open(p,'rt',encoding='utf-8') as f:return [json.loads(line) for line in f]
start=time.perf_counter();rows=gz(reg['TRAIN_ledger']);pairs=gz(reg['paired_ledger']);split=load('data/metadata/folio_split.json')
for r in rows:assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['source_id'] in ('ZL','IT')
cohorts={s:[r for r in rows if r['source_id']==s] for s in ('ZL','IT')};cohorts['PAIR']=[p['ZL']['row'] for p in pairs if p['corroborated']]
eligibility={r['group']:r['eligible_train'] for r in load('results/E329/v1/group_eligibility.json')};summaries={};checkpoints=[]
for s,rs in cohorts.items():
    es=entries(rs,s);nodes=graph(es);savegz(R/(s+'_all_surface_nodes.jsonl.gz'),nodes)
    ranked=rank(nodes);dump(R/(s+'_candidate_rank.json'),[dict(rank=i+1,**{k:v for k,v in n.items() if k!='incidence'},E329_eligible_groups=[g for g in n['illustration_prose_groups'] if eligibility.get(g,False)]) for i,n in enumerate(ranked)])
    summaries[s]=cohort_summary(rs,nodes);checkpoints.append(dict(cohort=s,source_loci=len(rs),incidence_entries=len(es),surface_types=len(nodes),seconds=time.perf_counter()-start));dump(R/'checkpoints.json',checkpoints)
    assert time.perf_counter()-start<=reg['math_seconds_cap']
dump(R/'summary.json',dict(cohorts=summaries,reused_exact_E368_pairing=True,outcome_informed_corrective_role_view=True,old_E368_results_unchanged=True,no_semantic_or_intrinsic_unit_identity=True))
shared=summaries['PAIR'];pred=dict(G1='PENDING_INDEPENDENT',G2='PASS' if shared['candidate_complete_single_illustration_types']>=1 else 'FAIL',G3='PASS' if shared['candidate_single_spanning_multiple_illustration_types']>=1 else 'FAIL');dump(R/'predictions.json',pred)
dump(Path('data/metadata/E371_TRAIN_exposure.json'),dict(TRAIN_ledger_sha256=sha(reg['TRAIN_ledger']),paired_ledger_sha256=sha(reg['paired_ledger']),selected_source_rows=len(rows),no_new_native_text_or_image=True,reused_exploratory_TRAIN_only=True,no_protected_content=True,source_roles_not_independent_image_or_name_certification=True))
assert sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<=reg['new_artifact_cap_bytes']
print(dict(summary=load(R/'summary.json'),predictions=pred,seconds=time.perf_counter()-start))
