"""Literal positive checks and delayed teachers, no search adapter/CSP import."""
from pathlib import Path
import sys,time,collections,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read,certificate,formal_extension,ud
start=time.monotonic()
for n in ['preregistration','schema_amendment_v2','input_freeze_v2','output_freeze_v2','audit_method_freeze']:verify_bindings(load('data/metadata/E638_'+n+'.json')['bindings'])
for tag in ['E638_ANSWERFREE_CONTROL_PREPARATION_V2','E638_BLIND_SPARSE_CONTROL_CURRICULUM_V2']:check_guard(tag)
out=Path('results/E638/v2');summary=load(out/'summary.json');p=load('data/metadata/E638_preregistration.json');cases={c['case_id']:c for c in read(out/'cases_without_answers.jsonl.gz')};assert len(cases)==32 and summary['status']=='COMPLETE_EXECUTION' and summary['processed']==32
oldtruth={t['model_id']:t for t in load('results/E610/v1/control_truth_AUDIT_ONLY.json')};newtruth={t['model_id']:t for t in load('results/E631/v1/control_truth_AUDIT_ONLY.json')};prior=load('results/E635/v1/MATRIX/AUDIT_V2/best_matrix_answers_AUDIT_DERIVED.json');counts={'0':collections.Counter(),'1':collections.Counter()};by_sample={18:collections.Counter(),42:collections.Counter()};formalcounts={18:collections.Counter(),42:collections.Counter()};proofs={};answers={};profiles=[];unary_negative_checks=[]
def unary_oracle(groups,seconds=15):
    # Different, simple dictionary/owner DFS; at most unary rows, no bit masks.
    deadline=time.monotonic()+seconds;seen=set();nodes=0
    class Censored(Exception):pass
    filtered=[[dict(row) for row in g if all(len(v)==1 for u,v in row)] for g in groups]
    def visit(key):
        nonlocal nodes
        if time.monotonic()>=deadline or nodes>=100000:raise Censored()
        nodes+=1;identity=tuple(sorted(key.items()))
        if identity in seen:return False
        seen.add(identity);owner={v:u for u,v in key.items()};pending=[]
        for g in filtered:
            compatible=[row for row in g if all((u not in key or key[u]==v) and (v not in owner or owner[v]==u) for u,v in row.items())]
            if not compatible:return False
            if not any(all(u in key for u in row) for row in compatible):pending.append(compatible)
        if not pending:return True
        for row in min(pending,key=len):
            new=dict(key);new.update(row)
            if visit(new):return True
        return False
    try:status='POSSIBLE' if visit({}) else 'IMPOSSIBLE'
    except Censored:status='UNKNOWN_CENSORED'
    return dict(status=status,nodes=nodes,states=len(seen),seconds=seconds-(deadline-time.monotonic()))
for path,cid in zip(summary['decision_paths'],p['case_ids']):
    d=load(path);c=cases[cid];s=c['spec'];assert d['case_id']==cid and d['no_teacher_or_old_key_parsed'];old,=read(c['source_table_path']);assert old['tables']['status']=='COMPLETE' and c['groups']==[[r['bindings'] for r in g['rows']] for g in old['tables']['tables']]
    teacher=newtruth[c['model_id']] if c['sample_groups']==42 else oldtruth[c['old_model_ids'][0]];key=dict(teacher['actual_key']);assert set(key)==set(s['unit_inventory']) and sum(len(v)==2 for v in key.values())<=1 and certificate(key,s)['full_completion_count']==1
    proofs[cid]=[]
    for K in ['0','1']:
        r=d['results_by_K'][K];counts[K][r['status']]+=1;assert r['no_child_negative_to_parent_transfer'] and r['max_expanded_units']==int(K)
        if r['status']=='POSSIBLE':
            w=r['witness'];partial=dict(w['bindings']);assert len(partial)==len(w['bindings']);cert=certificate(partial,s);assert cert['full_completion_count']==w['full_completion_count'] and cert['unassigned_units']==w['unassigned_units'] and len(w['chosen_input_row_indices'])==len(c['groups'])
            for group,i in zip(c['groups'],w['chosen_input_row_indices']):assert type(i) is int and 0<=i<len(group) and all(u in partial and partial[u]==v for u,v in group[i])
            full=dict(r['full_sparse_key']);assert set(full)==set(s['unit_inventory']) and len(full)==len(r['full_sparse_key']) and certificate(full,s)['full_completion_count']==1 and all(full[u]==v for u,v in partial.items()) and sum(len(v)==2 for v in full.values())<=int(K)
            if ud(list(full.values())):formal=dict(full_bindings=r['full_sparse_key'],UD_completion_lower_bound=1,unrestricted_count_not_UD_count=True)
            else:
                observed={a for g in s['observed_option_groups'] for raw in g for a in raw};assert set(''.join(partial.values()))<=observed;formal=formal_extension(partial,s)
            if formal is not None:assert sum(len(v)==2 for u,v in formal['full_bindings'])<=int(K) and certificate(dict(formal['full_bindings']),s)['full_completion_count']==1 and ud([v for u,v in formal['full_bindings']])
            proofs[cid].append(dict(proof_id=cid+'_K'+K,source='FRESH_SPARSE_CONTROL',K=int(K),ordinary_certificate=cert,full_sparse_key=r['full_sparse_key'],formal_certificate=formal,teacher_key_recovery_claim=False))
        elif r['status']=='IMPOSSIBLE':
            assert K=='0' and r['witness'] is None and r['parent_status']=='NOT_INFERRED' and len(r['branches'])==1
            check=unary_oracle(c['groups']);assert check['status']!='POSSIBLE';unary_negative_checks.append(dict(case_id=cid,engine_status='IMPOSSIBLE',independent=check,no_parent_negative=True))
        else:assert r['status']=='UNKNOWN_CENSORED' and r['stop_reason'] and r['parent_status']=='NOT_INFERRED'
    if all(len(v)==1 for v in key.values()):assert d['results_by_K']['0']['status']=='POSSIBLE'
    ordinary='POSSIBLE' if proofs[cid] else prior[cid]['ordinary_status'];formal='POSSIBLE' if any(e['formal_certificate'] for e in proofs[cid]) else prior[cid]['formal_UD_status'];assert ordinary in ['POSSIBLE','UNKNOWN_CENSORED'];by_sample[c['sample_groups']][d['results_by_K']['1']['status']]+=1;formalcounts[c['sample_groups']][formal]+=1;answers[cid]=dict(fresh_K0=d['results_by_K']['0']['status'],fresh_K1=d['results_by_K']['1']['status'],best_ordinary_status=ordinary,best_formal_status=formal,proof_ids=[e['proof_id'] for e in proofs[cid]],prior_exact_answers_retained=True);profiles.append(dict(case_id=cid,seconds_by_K={k:r['seconds'] for k,r in d['results_by_K'].items()},nodes_by_K={k:r['nodes'] for k,r in d['results_by_K'].items()},branches_by_K={k:len(r['branches']) for k,r in d['results_by_K'].items()}));assert time.monotonic()-start<1200
gate=counts['1']=={'POSSIBLE':32};assert summary['gate_pass']==gate and summary['counts_by_K']=={k:dict(v) for k,v in counts.items()} and summary['K1_by_sample']=={str(k):dict(v) for k,v in by_sample.items()} and 'Ran 29 tests' in (out/'fixtures.txt').read_text(encoding='utf8')
dump(out/'audited_control_answers.json',answers);dump(out/'positive_proofs_AUDIT_DERIVED.json',proofs);dump(out/'resource_profile.json',profiles);dump(out/'unary_negative_checks.json',unary_negative_checks);dump(out/'independent_sparse_control_audit.json',dict(status='pass_literal_sparse_control_evidence',P1=True,P2=True,P3=True,P4=True,P5=True,all_complete=True,gate_pass=gate,primary_prediction='PASS' if gate else 'FAIL_KNOWN_CONTROL_CENSORS',cases=32,questions=64,fixtures=29,counts_by_K={k:dict(v) for k,v in counts.items()},K1_by_sample={str(k):dict(v) for k,v in by_sample.items()},best_formal_by_sample={str(k):dict(v) for k,v in formalcounts.items()},unary_independently_confirmed_negatives=sum(c['independent']['status']=='IMPOSSIBLE' for c in unary_negative_checks),unary_unconfirmed=sum(c['independent']['status']=='UNKNOWN_CENSORED' for c in unary_negative_checks),native_NOTRUN=True,root_prior_teacher_exposure_disclosed=True,initial_schema_failure_preserved=True,no_adapter_or_CSP_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',gate_pass=gate,counts={k:dict(v) for k,v in counts.items()},seconds=time.monotonic()-start))
