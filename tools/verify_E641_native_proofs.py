"""Literal native child audit and independently qualified dictionary/owner checks."""
from pathlib import Path
import sys,time,collections,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read,certificate,formal_extension,fits,ud
from tools.E635_prefix_full_key_v2 import retain_formal_full_key
from src.statistics.sparse_refutation_verifier import verify_sparse_negative
start=time.monotonic()
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','controls_code_freeze','controls_output_freeze','native_readiness_freeze','native_output_freeze','native_audit_method_freeze']:verify_bindings(load('data/metadata/E641_'+n+'.json')['bindings'])
for tag in ['E641_SOURCEFREE_SPARSE_PROOF_QUALIFICATION','E641_INDEPENDENT_SOURCEFREE_SPARSE_PROOF_AUDIT','E641_FRESH_PROOF_SPARSE_CONTROLS','E641_INDEPENDENT_CONTROL_PROOF_AUDIT','E641_FRESH_PROOF_SPARSE_NATIVE']:check_guard(tag)
p=load('data/metadata/E641_preregistration.json');summary=load('results/E641/v1/NATIVE/summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['processed']==32 and summary['fixtures']==54 and 'Ran 54 tests' in Path('results/E641/v1/NATIVE/fixtures.txt').read_text(encoding='utf8')
out=Path('results/E641/v1/AUDIT');out.mkdir(exist_ok=False);(out/'negative_checks').mkdir();cases={c['case_id']:c for c in read('results/E634/v1/cases_without_answers.jsonl.gz') if c['kind']=='NATIVE_ROUTE_UNION'};index={x['case_id']:x for x in load('results/E639/v1/INPUT/index.json')};parents={cid:[] for cid in cases};children={cid:{str(K):dict(best_status='UNKNOWN_CENSORED',fresh_status=None,independent_status=None,refs=[]) for K in [0,1]} for cid in cases};childkeys={cid:{str(K):[] for K in [0,1]} for cid in cases};checks=[];fresh={'0':collections.Counter(),'1':collections.Counter()};confirmed={'0':collections.Counter(),'1':collections.Counter()};profiles=[]
def parent_add(cid,key,source,formal=None):
    s=cases[cid]['spec'];cert=certificate(key,s);formal=retain_formal_full_key(key,s,formal) if formal is not None else None
    e=next((e for e in parents[cid] if e['ordinary_certificate']['bindings']==cert['bindings']),None)
    if e is None:e=dict(proof_id=cid+'_P'+str(len(parents[cid])).zfill(3),ordinary_certificate=cert,formal_certificate=formal,source_refs=[source]);parents[cid].append(e)
    else:
        e['source_refs'].append(source)
        if e['formal_certificate'] is None and formal is not None:e['formal_certificate']=formal
    return e
def child_add(cid,K,full,partial,source,formal=None):
    s=cases[cid]['spec'];assert set(full)==set(s['unit_inventory']) and certificate(full,s)['full_completion_count']==1 and sum(len(v)==2 for v in full.values())<=int(K) and all(full[u]==v for u,v in partial.items());assert children[cid][K]['best_status']!='IMPOSSIBLE';parent=parent_add(cid,partial,source,formal)
    if formal is not None:assert sum(len(v)==2 for u,v in formal['full_bindings'])<=int(K)
    e=dict(full_sparse_key=[[u,full[u]] for u in s['unit_inventory']],ordinary_certificate=certificate(partial,s),formal_certificate=parent['formal_certificate'] if parent['formal_certificate'] is not None and sum(len(v)==2 for u,v in parent['formal_certificate']['full_bindings'])<=int(K) else None,parent_proof_id=parent['proof_id'],source_refs=[source]);childkeys[cid][K].append(e);children[cid][K]['best_status']='POSSIBLE';children[cid][K]['refs'].append(source)
prior=load('results/E639/v1/AUDIT/positive_proofs_AUDIT_DERIVED.json')
for cid in cases:
    for e in prior[cid]:parent_add(cid,dict(e['ordinary_certificate']['bindings']),dict(kind='INHERITED_EXACT_E639',proof_id=e['proof_id']),e['formal_certificate'])
for path,cid in zip(summary['decision_paths'],[x['case_id'] for x in load('results/E639/v1/INPUT/index.json')]):
    c,=read(index[cid]['path']);assert c['case_id']==cid and all(c[k]==v for k,v in cases[cid].items());s=c['spec'];old,=read(c['source_table_path']);assert old['tables']['status']=='COMPLETE' and c['groups']==[[r['bindings'] for r in g['rows']] for g in old['tables']['tables']];d,=read(path);assert d['case_id']==cid and d['no_old_key_teacher_or_proposed_word_seed']
    for K in ['0','1']:
        r=d['results_by_K'][K];assert r['max_expanded_units']==int(K) and r['no_child_negative_to_parent_transfer'];fresh[K][r['status']]+=1;entry=children[cid][K];entry['fresh_status']=r['status'];entry['best_status']=r['status'];profiles.append(dict(case_id=cid,K=int(K),status=r['status'],seconds=r['seconds'],nodes=r['nodes'],branches=len(r['branches'])))
        if r['status']=='POSSIBLE':
            w=r['witness'];partial=dict(w['bindings']);cert=certificate(partial,s);assert len(partial)==len(w['bindings']) and cert['full_completion_count']==w['full_completion_count'] and cert['unassigned_units']==w['unassigned_units'] and len(w['chosen_input_row_indices'])==len(c['groups'])
            for g,i in zip(c['groups'],w['chosen_input_row_indices']):assert type(i) is int and 0<=i<len(g) and all(u in partial and partial[u]==v for u,v in g[i])
            full=dict(r['full_sparse_key']);assert len(full)==len(r['full_sparse_key']);formal=None
            if ud(list(full.values())):formal=dict(full_bindings=r['full_sparse_key'],UD_completion_lower_bound=1,unrestricted_count_not_UD_count=True)
            else:
                observed={a for g in s['observed_option_groups'] for raw in g for a in raw};assert set(''.join(partial.values()))<=observed;formal=formal_extension(partial,s)
            child_add(cid,K,full,partial,dict(kind='FRESH_SPARSE_NATIVE',K=int(K)),formal)
        elif r['status']=='IMPOSSIBLE':
            assert r['witness'] is None and r['parent_status']=='NOT_INFERRED' and all(b['status']=='IMPOSSIBLE' for b in r['branches']) and len(r['branches'])==(1 if K=='0' else len(s['unit_inventory']))
            a=verify_sparse_negative(s['unit_inventory'],s['atom_alphabet'],c['groups'],r,max_codeword_length=s['max_codeword_length'],max_expanded_units=int(K),max_seconds=60);ap=out/'negative_checks'/(cid+'_K'+K+'.json');dump(ap,dict(case_id=cid,K=int(K),literal_proof_verification=a,producer_negative_retained=True,no_parent_negative=True));checks.append(ap.as_posix());assert a['status'] in ['VERIFIED','UNKNOWN_CENSORED'],(cid,K,'INVALID_REFUTATION',a);entry['independent_status']=a['status'];entry['best_status']='IMPOSSIBLE' if a['status']=='VERIFIED' else 'UNKNOWN_CENSORED';entry['refs'].append(dict(kind='LITERAL_VERIFIED_CHILD_REFUTATION' if a['status']=='VERIFIED' else 'UNCONFIRMED_PRODUCER_NEGATIVE',path=ap.as_posix()))
        else:assert r['status']=='UNKNOWN_CENSORED' and r['stop_reason']
        confirmed[K][entry['best_status']]+=1
    assert time.monotonic()-start<1200;dump(out/'progress.json',dict(processed_cases=sum(fresh['0'].values()),confirmed_counts={k:dict(v) for k,v in confirmed.items()},seconds=time.monotonic()-start));print(dict(audited=cid,status_by_K={K:children[cid][K]['best_status'] for K in ['0','1']}),flush=True)
assert summary['counts_by_K']=={k:dict(v) for k,v in fresh.items()}
# Retain exact-predicate E639child rejections separately from fresh proof checks.
previous=load('results/E639/v1/AUDIT/child_answers_AUDIT_DERIVED.json')
for cid in cases:
    for K in ['0','1']:
        if previous[cid][K]['best_status']=='IMPOSSIBLE':
            assert children[cid][K]['best_status']!='POSSIBLE'
            children[cid][K]['best_status']='IMPOSSIBLE'
            children[cid][K]['refs'].append(dict(kind='INHERITED_EXACT_E639_CONFIRMED_CHILD_NEGATIVE',case_id=cid,K=int(K)))
# Prior exact-predicate partial keys can themselves certify a sparse child.
for cid in cases:
    s=cases[cid]['spec']
    for e in list(parents[cid]):
        partial=dict(e['ordinary_certificate']['bindings']);twos=sum(len(v)==2 for v in partial.values())
        for K in ['0','1']:
            if twos>int(K):continue
            full=dict(partial);missing=[u for u in s['unit_inventory'] if u not in full];free=[a for a in s['atom_alphabet'] if a not in set(full.values())];assert len(free)>=len(missing);full.update(zip(missing,free));formal=e['formal_certificate'];formal=formal if formal is not None and sum(len(v)==2 for u,v in formal['full_bindings'])<=int(K) else None;child_add(cid,K,full,partial,dict(kind='INHERITED_OR_VERIFIED_PARENT_KEY_WITHIN_CHILD',parent_proof_id=e['proof_id']),formal)
implications=[]
for cid,c in cases.items():
    if c['sample_groups']!=42:continue
    weak='S18_'+c['model_id'].removesuffix('_42');assert cases[weak]['spec']==dict(c['spec'],observed_option_groups=c['spec']['observed_option_groups'][:18])
    for K in ['0','1']:
        if children[weak][K]['best_status']=='IMPOSSIBLE':
            assert children[cid][K]['best_status']!='POSSIBLE';children[cid][K]['best_status']='IMPOSSIBLE';ref=dict(kind='CONFIRMED_NEGATIVE18_TO42',source_case_id=weak,K=int(K));children[cid][K]['refs'].append(ref);implications.append(dict(target_case_id=cid,**ref))
        for e in list(childkeys[cid][K]):
            child_add(weak,K,dict(e['full_sparse_key']),dict(e['ordinary_certificate']['bindings']),dict(kind='LITERAL_POSITIVE42_TO18',source_case_id=cid,K=int(K)),e['formal_certificate']);implications.append(dict(target_case_id=weak,source_case_id=cid,K=int(K),kind='LITERAL_POSITIVE42_TO18'))
best={};members={};oldmembers={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};minimums={}
for cid,c in cases.items():
    s=c['spec'];best[cid]=dict(ordinary_status='POSSIBLE' if parents[cid] else 'UNKNOWN_CENSORED',formal_UD_status='POSSIBLE' if any(e['formal_certificate'] for e in parents[cid]) else 'UNKNOWN_CENSORED',proof_ids=[e['proof_id'] for e in parents[cid]])
    lower=2 if children[cid]['1']['best_status']=='IMPOSSIBLE' else 1 if children[cid]['0']['best_status']=='IMPOSSIBLE' else 0;minimums[cid]=dict(conditional_lower_bound_expanded_units=lower,parent_key_existence_not_asserted=True,not_a_language_or_physical_script_bound=True)
    for oldmid in c['old_model_ids']:
        os=oldmembers[oldmid];assert all(os[k]==s[k] for k in s if k!='observed_option_groups');member=dict(os,observed_option_groups=os['observed_option_groups']+(s['observed_option_groups'][18:] if c['sample_groups']==42 else []));assert len(member['observed_option_groups'])==c['sample_groups'] and all(set(g)<=set(union) for g,union in zip(member['observed_option_groups'],s['observed_option_groups']));supported=[e for e in parents[cid] if fits(dict(e['ordinary_certificate']['bindings']),member)];mid='S'+str(c['sample_groups'])+'_'+oldmid.removesuffix('_18')+'_'+str(c['sample_groups']);members[mid]=dict(union_case_id=cid,ordinary_status='POSSIBLE' if supported else 'UNKNOWN_CENSORED',formal_UD_status='POSSIBLE' if any(e['formal_certificate'] for e in supported) else 'UNKNOWN_CENSORED',proof_ids=[e['proof_id'] for e in supported],child_status_by_K={K:'IMPOSSIBLE' if children[cid][K]['best_status']=='IMPOSSIBLE' else 'POSSIBLE' if any(fits(dict(e['full_sparse_key']),member) for e in childkeys[cid][K]) else 'UNKNOWN_CENSORED' for K in ['0','1']})
assert len(members)==512 and time.monotonic()-start<1200
def sample_counts(mapping,field):return {str(n):dict(collections.Counter(v[field] for cid,v in mapping.items() if cid.startswith('S'+str(n)+'_'))) for n in [18,42]}
childcounts={str(n):{K:dict(collections.Counter(children[cid][K]['best_status'] for cid,c in cases.items() if c['sample_groups']==n)) for K in ['0','1']} for n in [18,42]};k0pass=all(children[cid]['0']['best_status']=='IMPOSSIBLE' for cid in cases)
for name,obj in [('child_answers_AUDIT_DERIVED.json',children),('child_positive_keys_AUDIT_DERIVED.json',childkeys),('positive_proofs_AUDIT_DERIVED.json',parents),('best_native_answers_AUDIT_DERIVED.json',best),('member_projections_AUDIT_DERIVED.json',members),('prefix_implications_AUDIT_DERIVED.json',implications),('conditional_expansion_lower_bounds.json',minimums),('resource_profile.json',profiles)]:dump(out/name,obj)
dump(out/'independent_native_sparse_audit.json',dict(status='pass_source_bound_proof_carrying_sparse_matrix',P1=True,P2=True,P3=True,P4=True,P5=True,all_complete=True,cases=32,questions=64,fixtures=54,sourcefree_proof_qualified_questions=21392,fresh_counts_by_K={k:dict(v) for k,v in fresh.items()},independent_before_prior_prefix_counts_by_K={k:dict(v) for k,v in confirmed.items()},best_child_counts_by_sample_K=childcounts,K0_consistency_prediction='PASS' if k0pass else 'FAIL_OR_INCOMPLETE',negative_check_paths=checks,best_parent_ordinary_by_sample=sample_counts(best,'ordinary_status'),best_parent_formal_by_sample=sample_counts(best,'formal_UD_status'),member_parent_ordinary_by_sample=sample_counts(members,'ordinary_status'),member_parent_formal_by_sample=sample_counts(members,'formal_UD_status'),no_child_negative_to_parent_transfer=True,no_adapter_or_bitset_import=True,no_negative_search=True,literal_refutation_verifier=True,prior_E639_child_negatives_retained=True,no_language_identification=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',children=childcounts,parent_ordinary=sample_counts(best,'ordinary_status'),seconds=time.monotonic()-start))
