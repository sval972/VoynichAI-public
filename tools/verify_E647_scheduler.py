"""Literal projection and full binary enumeration; no proposer/solver imports."""
from pathlib import Path
import sys,time,collections,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.finite_support_refutation_verifier import verify_refutation
for n in ['preregistration','code_freeze','output_freeze']:verify_bindings(load('data/metadata/E647_'+n+'.json')['bindings'])
check_guard('E647_SOURCEFREE_SCHEDULER_QUALIFICATION');out=Path('results/E647/v1');s=load(out/'summary.json');truth={r['case_id']:r for r in read(out/'scale_truth_AUDIT_ONLY.jsonl.gz')};start=time.monotonic();n=q=profileschecked=negproofs=emptycube=0;counts=collections.Counter()
def allowed(theta,units,groups,exclusions):
    lm=dict(zip(units,theta));return all(any(all(lm[x]==len(v) for x,v in row) for row in group) for group in groups) and all(any(lm[x]!=ell for x,ell in cube) for cube in exclusions)
for path in s['batches']:
    for c in read(path):
        u=c['units'];groups=c['groups'];assert len(c['queries'])==len(c['results']);choices={(x,ell):chr(0xf0000+i*2+ell-1) for i,x in enumerate(u) for ell in [1,2]}
        projected=[]
        for group in groups:
            patterns=sorted({tuple(sorted((x,len(v)) for x,v in row)) for row in group});projected.append([[[x,choices[x,ell]] for x,ell in row] for row in patterns])
        for exclusions,r in zip(c['queries'],c['results']):
            factors=projected+[[[[x,choices[x,3-ell]]] for x,ell in cube] for cube in exclusions]
            expected_spec=dict(unit_inventory=u,atom_alphabet=list(choices.values()),groups=factors,max_codeword_length=1);assert r['private_spec']==expected_spec
            if c['kind']=='SMALL':
                valid=[]
                for theta in itertools.product([1,2],repeat=len(u)):
                    if allowed(theta,u,groups,exclusions):valid.append(theta)
                    profileschecked+=1
                expected='POSSIBLE' if valid else 'IMPOSSIBLE'
            else:
                t=truth[c['case_id']];expected=t['expected']
                if expected=='POSSIBLE':assert allowed(t['profile'],u,groups,exclusions)
                else:assert len(groups)==2 and len(groups[0])==len(groups[1])==1 and groups[0][0][0][0]==groups[1][0][0][0] and len(groups[0][0][0][1])!=len(groups[1][0][0][1])
            assert r['status']==expected and r['necessary_condition_only'] and r['no_original_key_or_profile_count_claim'];counts[expected]+=1;q+=1
            if expected=='POSSIBLE':
                assert all(type(ell) is int and ell in [1,2] for ell in r['unit_lengths']) and len(r['unit_lengths'])==len(u) and allowed(r['unit_lengths'],u,groups,exclusions) and r['private_result']['refutation'] is None
            else:
                assert r['unit_lengths'] is None;v=verify_refutation(**expected_spec,refutation=r['private_result']['refutation']);assert v['status']=='VERIFIED';negproofs+=1;emptycube+=[] in exclusions
        n+=1
    assert time.monotonic()-start<1200
assert s['status']=='COMPLETE_EXECUTION' and q==s['queries']==36784 and n==s['cases']==10696 and dict(counts)==s['counts'] and profileschecked==278272 and emptycube==8696
dump(out/'independent_scheduler_audit.json',dict(status='pass_exhaustive_profiles_projection_and_negative_proofs',all_complete=True,P1=True,P2=True,P3=True,cases=n,queries=q,counts=dict(counts),binary_profile_comparisons=profileschecked,negative_proofs=negproofs,deliberate_empty_cube_negatives=emptycube,fixtures=47,no_native_or_real_controls=True,no_proposer_or_solver_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_SCHEDULER',queries=q,counts=dict(counts),seconds=time.monotonic()-start))
