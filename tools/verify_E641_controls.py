"""Independent literal control gate and sparse proof checking; no search import."""
from pathlib import Path
import sys,gzip,json,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read,certificate,ud,formal_extension
from src.statistics.sparse_refutation_verifier import verify_sparse_negative
start=time.monotonic()
for n in ['preregistration','qualification_code_freeze','controls_code_freeze','controls_output_freeze']:verify_bindings(load('data/metadata/E641_'+n+'.json')['bindings'])
check_guard('E641_FRESH_PROOF_SPARSE_CONTROLS');out=Path('results/E641/v1/CONTROLS');summary=load(out/'summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['processed']==32;counts={'0':collections.Counter(),'1':collections.Counter()};proofs={};negatives=[];formalcounts={18:collections.Counter(),42:collections.Counter()};n=0
with gzip.open('results/E638/v2/cases_without_answers.jsonl.gz','rt',encoding='utf8') as f:
    for line,path in zip(f,summary['decision_paths']):
        c=json.loads(line);d,=read(path);assert c['case_id']==d['case_id'] and d['no_old_key_teacher_or_proposed_word_seed'];s=c['spec'];cid=c['case_id'];proofs[cid]=[]
        for K in ['0','1']:
            r=d['results_by_K'][K];counts[K][r['status']]+=1
            if r['status']=='POSSIBLE':
                w=r['witness'];key=dict(w['bindings']);cert=certificate(key,s);assert len(key)==len(w['bindings']) and cert['full_completion_count']==w['full_completion_count'] and cert['unassigned_units']==w['unassigned_units'] and len(w['chosen_input_row_indices'])==len(c['groups'])
                for g,i in zip(c['groups'],w['chosen_input_row_indices']):assert type(i) is int and 0<=i<len(g) and all(key.get(u)==v for u,v in g[i])
                full=dict(r['full_sparse_key']);assert set(full)==set(s['unit_inventory']) and len(full)==len(r['full_sparse_key']) and certificate(full,s)['full_completion_count']==1 and sum(len(v)==2 for v in full.values())<=int(K) and all(full[u]==v for u,v in key.items())
                if ud(list(full.values())):formal=dict(full_bindings=r['full_sparse_key'],UD_completion_lower_bound=1,unrestricted_count_not_UD_count=True)
                else:
                    observed={a for g in s['observed_option_groups'] for raw in g for a in raw};assert set(''.join(key.values()))<=observed;formal=formal_extension(key,s)
                proofs[cid].append(dict(K=int(K),ordinary_certificate=cert,full_sparse_key=r['full_sparse_key'],formal_certificate=formal,teacher_key_recovery_claim=False))
            elif r['status']=='IMPOSSIBLE':
                assert K=='0';v=verify_sparse_negative(s['unit_inventory'],s['atom_alphabet'],c['groups'],r,max_codeword_length=s['max_codeword_length'],max_expanded_units=int(K),max_seconds=60);assert v['status']=='VERIFIED';negatives.append(dict(case_id=cid,K=int(K),verification=v))
            else:assert r['status']=='UNKNOWN_CENSORED' and r['stop_reason']
        formalcounts[c['sample_groups']]['POSSIBLE' if any(e['formal_certificate'] for e in proofs[cid]) else 'UNKNOWN_CENSORED']+=1;n+=1;assert time.monotonic()-start<1200
assert n==32 and summary['counts_by_K']=={k:dict(v) for k,v in counts.items()};gate=counts['1']=={'POSSIBLE':32};dump(out/'positive_proofs_AUDIT_DERIVED.json',proofs);dump(out/'negative_proofs_audit.json',negatives);dump(out/'independent_control_proof_audit.json',dict(status='pass_literal_control_certificates',P1=True,P2=True,P3=True,P4=True,P5=True,all_complete=True,gate_pass=gate,primary_prediction='PASS' if gate else 'FAIL_CONTROL_CENSORS',cases=32,questions=64,fixtures=54,counts_by_K={k:dict(v) for k,v in counts.items()},formal_by_sample={str(k):dict(v) for k,v in formalcounts.items()},negative_proofs_verified=len(negatives),no_adapter_or_decision_engine_import=True,no_teacher_parsed=True,native_NOTRUN=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_CONTROL_GATE',gate_pass=gate,counts={k:dict(v) for k,v in counts.items()}))
