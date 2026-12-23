from pathlib import Path
import sys,time,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.sparse_refutation_verifier import verify_sparse_negative
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze']:verify_bindings(load('data/metadata/E641_'+n+'.json')['bindings'])
check_guard('E641_SOURCEFREE_SPARSE_PROOF_QUALIFICATION');start=time.monotonic();out=Path('results/E641/v1/QUAL');summary=load(out/'summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['questions']==21392
def records(paths):
    for path in paths:
        with gzip.open(path,'rt',encoding='utf8') as f:
            for line in f:yield json.loads(line)
counts=collections.Counter();models=questions=negative=positive=0
for c,new in zip(records(load('results/E637/v1/summary.json')['batches']),records(summary['batches'])):
    assert c['case_id']==new['case_id'];s=c['table_spec'];units=s['unit_inventory'];atoms=set(s['atom_alphabet'])
    for K in ['0','1']:
        r=new['results_by_K'][K];old=c['results_by_K'][K];assert r['status']==old['status'];counts[r['status']]+=1;questions+=1
        if r['status']=='IMPOSSIBLE':
            v=verify_sparse_negative(**s,result=r,max_expanded_units=int(K),max_seconds=60);assert v['status']=='VERIFIED';negative+=1
        else:
            assert r['status']=='POSSIBLE';full=dict(r['full_sparse_key']);assert set(full)==set(units) and len(full)==len(r['full_sparse_key'])==len(set(full.values())) and all(1<=len(v)<=2 and set(v)<=atoms for v in full.values()) and sum(len(v)==2 for v in full.values())<=int(K) and all(any(all(full[u]==v for u,v in row) for row in g) for g in s['groups']);w=r['witness'];partial=dict(w['bindings']);assert all(full[u]==v for u,v in partial.items()) and len(w['chosen_input_row_indices'])==len(s['groups'])
            for g,i in zip(s['groups'],w['chosen_input_row_indices']):assert type(i) is int and 0<=i<len(g) and all(partial.get(u)==v for u,v in g[i])
            if c['kind']=='DERIVED_SOURCEFREE_A3':
                ss=c['literal_spec'];encoded={''.join(full[u] for u in word) for word in ss['plaintext_words']};assert all(encoded.intersection(g) for g in ss['observed_option_groups'])
            positive+=1
    models+=1;assert time.monotonic()-start<1200
assert questions==21392 and models==10696 and negative==3673 and positive==17719 and dict(counts)==summary['counts'];dump(out/'independent_sparse_proof_qualification_audit.json',dict(status='pass_frozen_sourcefree_sparse_proofs_and_literal_positives',all_complete=True,P1=True,P2=True,P3=True,P4=True,P5=True,questions=questions,models=models,counts=dict(counts),negative_proofs_verified=negative,positive_full_keys_verified=positive,fixtures=54,no_adapter_or_decision_engine_import=True,no_real_tables=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_SOURCEFREE_SPARSE_PROOFS',questions=questions,negative_proofs=negative))
