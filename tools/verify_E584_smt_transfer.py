from pathlib import Path
import sys,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E584_preregistration.json','data/metadata/E584_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E584_SMT_KNOWN_CONTROL_TRANSFER');out=Path('results/E584/v1');models=load('results/E581/v1/models.json');prior={}
for path in load('results/E581/v1/summary.json')['decision_batches']:
    for row in load(path):prior[(row['model_name'],row['query_id'])]=row['result']['status']
packs={r['model_name']:load(r['input_path']) for r in models};order=[(r['model_name'],q['query_id']) for r in models for q in packs[r['model_name']]['queries']];summary=load(out/'summary.json');checked=[];counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);positive=0;agreement=0;former_unknown=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);old_status={}
for r in models:
    for ref in load('results/E581/v1/audit_references/'+r['model_name']+'.json'):old_status[(r['model_name'],ref['query_id'])]=ref['prior_status']
for path in summary['decision_batches']:
    for row in load(path):
        identity=(row['model_name'],row['query_id']);checked.append(identity);pack=packs[row['model_name']];spec=pack['model'];q=pack['queries'][row['query_id']];result=row['result'];counts[result['status']]+=1
        if old_status[identity]=='UNKNOWN_CENSORED':former_unknown[result['status']]+=1
        if result['status']=='UNKNOWN_CENSORED':assert result['native_status']=='unknown' and result['reason_unknown'] and result['witness'] is None;continue
        assert result['status']==prior[identity];agreement+=1
        if result['status']=='POSSIBLE':
            positive+=1;w=result['witness'];key=dict(w['bindings']);words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_occurrences']));active={u for word in words for u in word};assert set(key)==active and len(key)==len(w['bindings']) and len(set(key.values()))==len(key);assert all(1<=len(v)<=spec['max_codeword_length'] and set(v)<=set(spec['atom_alphabet']) for v in key.values());assert all(any(''.join(key[u] for u in word)==raw for word in words) for raw in raws);assert all(''.join(key[u] for u in word)==raw for word,raw in q['constraints']);assert w['unassigned_units']==[u for u in spec['unit_inventory'] if u not in key];domain=sum(len(spec['atom_alphabet'])**n for n in range(1,spec['max_codeword_length']+1));assert w['full_completion_count']==math.perm(domain-len(key),len(spec['unit_inventory'])-len(key));assert result['native_status']=='sat'
        else:assert result['native_status']=='unsat' and result['negative_certificate']=='SMT_UNSAT_FINITE_MODEL'
assert checked==order[:len(checked)] and len(checked)==summary['queries'] and counts==summary['counts'];dump(out/'independent_smt_known_audit.json',dict(status='audited_smt_known_transfer',P1=True,P2=True,P3=True,P4=True,queries_processed=len(checked),queries_registered=12780,completed_agreements=agreement,positive_completion_witnesses=positive,counts=counts,former_unknowns=former_unknown,all_registered_processed=len(checked)==12780,all_independently_confirmed=len(checked)==12780 and counts['UNKNOWN_CENSORED']==0,no_solver_import=True,no_native_claim=True));print(load(out/'independent_smt_known_audit.json'))
