from pathlib import Path
import sys,copy,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read
p=load('data/metadata/E642_preregistration.json');verify_bindings(p['bindings']);check_guard('E642_INDEPENDENT_NATIVE_CERTIFICATE_AUDIT');audit=load('results/E642/v1/NATIVE/independent_certificate_replay_audit.json');assert audit['all_complete'];proofs=load('results/E642/v1/NATIVE/verified_replay_certificates.json');prior=load('results/E641/v1/AUDIT/child_answers_AUDIT_DERIVED.json');children=copy.deepcopy(prior);cases={}
for item in load('results/E639/v1/INPUT/index.json'):
    assert sha(item['path'])==item['sha256'];c,=read(item['path']);assert c['case_id']==item['case_id'];cases[c['case_id']]=c
for i,e in enumerate(proofs):
    if e['confirmed_status']!='IMPOSSIBLE':continue
    cid=e['original_case_id'];K=str(e['K']);assert children[cid][K]['best_status']!='POSSIBLE';children[cid][K]['best_status']='IMPOSSIBLE';children[cid][K]['refs'].append(dict(kind='E642_EXACT_OLD_WALK_LITERAL_REFUTATION',path='results/E642/v1/NATIVE/verified_replay_certificates.json',record_index=i,old_nodes=e['counter_comparison']['old_nodes'],old_states=e['counter_comparison']['old_states']))
implications=[]
for cid,c in cases.items():
    if c['sample_groups']!=42:continue
    weak='S18_'+c['model_id'].removesuffix('_42');assert cases[weak]['spec']==dict(c['spec'],observed_option_groups=c['spec']['observed_option_groups'][:18])
    for K in ['0','1']:
        if children[weak][K]['best_status']=='IMPOSSIBLE':
            assert children[cid][K]['best_status']!='POSSIBLE';children[cid][K]['best_status']='IMPOSSIBLE';ref=dict(kind='EXACT_SAME_K_NEGATIVE18_TO42',source_case_id=weak,K=int(K));children[cid][K]['refs'].append(ref);implications.append(dict(target_case_id=cid,**ref))
members=copy.deepcopy(load('results/E641/v1/AUDIT/member_projections_AUDIT_DERIVED.json'));oldmembers=load('results/E641/v1/AUDIT/member_projections_AUDIT_DERIVED.json')
for mid,m in members.items():
    for K in ['0','1']:
        if children[m['union_case_id']][K]['best_status']=='IMPOSSIBLE':
            assert m['child_status_by_K'][K]!='POSSIBLE';m['child_status_by_K'][K]='IMPOSSIBLE'
    assert all(m[k]==oldmembers[mid][k] for k in m if k!='child_status_by_K')
counts={str(n):{K:dict(collections.Counter(children[cid][K]['best_status'] for cid,c in cases.items() if c['sample_groups']==n)) for K in ['0','1']} for n in [18,42]};membercounts={str(n):{K:dict(collections.Counter(m['child_status_by_K'][K] for mid,m in members.items() if mid.startswith('S'+str(n)+'_'))) for K in ['0','1']} for n in [18,42]};out=Path('results/E642/v1/CONSOLIDATED');out.mkdir(exist_ok=False);dump(out/'child_answers.json',children);dump(out/'member_child_evidence.json',members);dump(out/'prefix_implications.json',implications);dump(out/'conditional_expansion_lower_bounds.json',{cid:dict(conditional_lower_bound_expanded_units=2 if children[cid]['1']['best_status']=='IMPOSSIBLE' else 1 if children[cid]['0']['best_status']=='IMPOSSIBLE' else 0,parent_key_existence_not_asserted=True) for cid in cases});parentpath='results/E641/v1/AUDIT/best_native_answers_AUDIT_DERIVED.json';parents=load(parentpath);dump(out/'parent_evidence_reference.json',dict(path=parentpath,sha256=sha(parentpath),unchanged=True,no_child_negative_to_parent_transfer=True,ordinary_by_sample={str(n):dict(collections.Counter(v['ordinary_status'] for cid,v in parents.items() if cid.startswith('S'+str(n)+'_'))) for n in [18,42]},formal_by_sample={str(n):dict(collections.Counter(v['formal_UD_status'] for cid,v in parents.items() if cid.startswith('S'+str(n)+'_'))) for n in [18,42]}));dump(out/'summary.json',dict(status='pass_exact_walk_child_evidence_and_prefix_closure',all_complete=True,native_targets=20,confirmed_replay_negatives=audit['confirmed_negatives'],child_counts_by_sample_K=counts,member_child_counts_by_sample_K=membercounts,parent_evidence_unchanged=True,no_new_parent_positive_or_negative=True));print(dict(status='CONSOLIDATED',child_counts=counts))
