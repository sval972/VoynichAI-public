from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read
for n in ['preregistration','qualification_output_freeze','qualification_readiness_freeze','native_output_freeze','consolidation_audit_method_freeze']:verify_bindings(load('data/metadata/E642_'+n+'.json')['bindings'])
check_guard('E642_CHILD_EVIDENCE_CONSOLIDATION');old=load('results/E641/v1/AUDIT/child_answers_AUDIT_DERIVED.json');expected={cid:{K:e['best_status'] for K,e in ks.items()} for cid,ks in old.items()};proofs=load('results/E642/v1/NATIVE/verified_replay_certificates.json')
for e in proofs:
    if e['confirmed_status']=='IMPOSSIBLE':assert e['verification']['status']=='VERIFIED' and e['counter_comparison']['status']=='EXACT_COMPLETED_WALK';expected[e['original_case_id']][str(e['K'])]='IMPOSSIBLE'
cases={}
for x in load('results/E639/v1/INPUT/index.json'):
    assert sha(x['path'])==x['sha256'];c,=read(x['path']);assert c['case_id']==x['case_id'];cases[c['case_id']]=c
for cid,c in cases.items():
    if c['sample_groups']==42:
        weak='S18_'+c['model_id'].removesuffix('_42');a=cases[weak]['spec'];b=c['spec'];assert set(a)==set(b) and all(a[k]==b[k] for k in a if k!='observed_option_groups') and a['observed_option_groups']==b['observed_option_groups'][:18]
        for K in ['0','1']:
            if expected[weak][K]=='IMPOSSIBLE':expected[cid][K]='IMPOSSIBLE'
out=Path('results/E642/v1/CONSOLIDATED');actual=load(out/'child_answers.json');assert set(actual)==set(old)==set(expected)
for cid in expected:
    for K in ['0','1']:
        assert actual[cid][K]['best_status']==expected[cid][K] and all(actual[cid][K][k]==old[cid][K][k] for k in old[cid][K] if k not in ['refs','best_status'])
members=load(out/'member_child_evidence.json');original_members=load('results/E641/v1/AUDIT/member_projections_AUDIT_DERIVED.json');assert len(members)==len(original_members)==512
for mid,m in members.items():
    prior=original_members[mid];assert all(m[k]==prior[k] for k in prior if k!='child_status_by_K')
    for K in ['0','1']:assert m['child_status_by_K'][K]==('IMPOSSIBLE' if expected[m['union_case_id']][K]=='IMPOSSIBLE' else prior['child_status_by_K'][K])
summary=load(out/'summary.json');counts={str(n):{K:dict(collections.Counter(expected[cid][K] for cid in expected if cid.startswith('S'+str(n)+'_'))) for K in ['0','1']} for n in [18,42]};assert counts==summary['child_counts_by_sample_K'];bounds=load(out/'conditional_expansion_lower_bounds.json')
for cid,ks in expected.items():assert bounds[cid]['conditional_lower_bound_expanded_units']==(2 if ks['1']=='IMPOSSIBLE' else 1 if ks['0']=='IMPOSSIBLE' else 0) and bounds[cid]['parent_key_existence_not_asserted']
ref=load(out/'parent_evidence_reference.json');assert ref['unchanged'] and ref['no_child_negative_to_parent_transfer'] and sha(ref['path'])==ref['sha256']==load('data/metadata/E642_preregistration.json')['bindings'][ref['path']];dump(out/'independent_consolidation_audit.json',dict(status='pass_recomputed_child_prefix_member_counts_and_unchanged_parents',P1=True,P2=True,P3=True,P4=True,P5=True,all_complete=True,cases=32,members=512,child_counts_by_sample_K=counts,verified_replay_certificates=20,no_new_parent_evidence=True,no_search_or_producer_import=True));print(dict(status='AUDITED_CONSOLIDATION',counts=counts))
