from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ('preregistration','code_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E748_'+name+'.json')['bindings'])
check_guard('E748_FIXED_SHUTDOWN_MATRIX');verify_bindings(load('data/metadata/E747_installation_freeze_v2.json')['bindings'])
copy=load('data/metadata/E748_adapter_copy.json');text=Path(copy['source']).read_text(encoding='utf8');assert sha(copy['source'])==copy['source_sha256'] and text.count(copy['old'])==1 and text.replace(copy['old'],copy['new'])==Path(copy['derived']).read_text(encoding='utf8') and sha(copy['derived'])==copy['derived_sha256']
matrix=load('data/metadata/E748_preregistration.json')['matrix'];rows=load('results/E748/v1/matrix_exits.json');assert [r['config'] for r in rows]==matrix and len(rows)==8
models=queries=paths=0;cellchecks=[]
def verify_answer(a,clauses,nvars):
    global models,queries
    queries+=1;assert a['status'] in ('SAT','UNSAT_UNVERIFIED') and a['proof_independently_checked'] is False
    if a['status']=='SAT':
        model=a['model'];signed=a['signed_model'];assert len(model)==len(signed)==nvars and {abs(l) for l in signed}==set(range(1,nvars+1));assert all(type(v) is bool for v in model) and all(model[abs(l)-1]==(l>0) for l in signed) and all(any(model[abs(l)-1]==(l>0) for l in c) for c in clauses);models+=1
    else:assert a['model'] is None and a['signed_model'] is None
for exit in rows:
    name=exit['cell'];out=Path('results/E748/v1')/name;assert exit==load('results/E748/v1/'+name+'_exit.json') and sha(exit['log'])==exit['log_sha256'] and not exit['timed_out']
    assert exit['payload_summary_exists'] and load(out/'summary.json')['payload_complete'];foundkeys=fullmaps=0
    expectedcode=3221226505 if exit['config']['proof'] else 0;assert exit['returncode']==expectedcode
    assert "'payload_complete': True" in Path(exit['log']).read_text(encoding='utf8')
    for label in 'ABCDEFGHI':
        old=readgz('results/E746/v1/'+label+'.jsonl.gz')[0];row=readgz(out/(label+'.jsonl.gz'))[0];enc=old['encoded'];assert row['input_sha256']==sha('results/E746/v1/'+label+'.jsonl.gz');blocks=[];keys=[]
        for j,a in enumerate(row['enumeration_answers']):
            verify_answer(a,enc['clauses']+blocks,len(enc['variables']))
            if j==len(row['enumeration_answers'])-1:assert a['status']=='UNSAT_UNVERIFIED';break
            accepted=row['accepted'][j];k=accepted['mapping'];assert a['status']=='SAT' and k not in keys and len(k)==len(set(k)) and all(a['model'][enc['key_variables'][c][v]-1] for c,v in enumerate(k));node=0;output=''
            for pn,ordinal in accepted['path']:
                assert pn==node and a['model'][enc['edge_variables'][node][ordinal]-1];edge=old['graph']['edges'][node][ordinal];assert all(k[c]==v for c,v in edge['assignments']);output+=old['compiler_records'][edge['record']]['emission'];node=edge['to']
            assert node is None and output==''.join(old['case']['alphabet'][k[c]] for c in old['case']['ciphertext']);paths+=1;keys.append(k);blocks.append([-enc['key_variables'][c][v] for c,v in enumerate(k)])
        assert blocks==row['blocking_clauses'] and set(map(tuple,keys))=={tuple(k['mapping']) for k in old['accepted']} and len(row['enumeration_answers'])==len(keys)+1;foundkeys+=len(keys)
        for q,reference in zip(row['all_full_map_queries'],old['all_full_map_queries']):
            k=q['mapping'];assert k==reference['mapping'];verify_answer(q['answer'],enc['clauses']+[[enc['key_variables'][c][v]] for c,v in enumerate(k)],len(enc['variables']));assert q['answer']['status']==('SAT' if reference['answer']['status']=='SAT' else 'UNSAT_UNVERIFIED');fullmaps+=1
    assert (foundkeys,fullmaps)==(12,35)
    if exit['config']['probe']:
        probe=load(out/'probe.json');assert probe['before'] in ('UNKNOWN','UNSAT_UNVERIFIED') and probe['after']=='UNSAT_UNVERIFIED';verify_answer(probe['unit'],[[1]],1)
        if not exit['config']['proof']:assert probe['proof'] is None
    cellchecks.append(dict(cell=name,returncode=exit['returncode'],retained_cases=9,retained_keys=12,retained_maps=35,probe=exit['config']['probe'],proof=exit['config']['proof']))
groups=defaultdict(list)
for r in rows:groups[r['config']['proof'],r['config']['probe']].append(r['returncode'])
stable=all(len(v)==2 and v[0]==v[1] for v in groups.values());off_ok=all(r['returncode']==0 for r in rows if not r['config']['proof']);on_fail=any(r['returncode']!=0 for r in rows if r['config']['proof']);absent_ok=all(r['returncode']==0 for r in rows if not r['config']['probe']);present_fail=any(r['returncode']!=0 for r in rows if r['config']['probe'])
P1=off_ok and on_fail;P2=absent_ok and present_fail;classification='NONDETERMINISTIC' if not stable else 'PROOF_ASSOCIATED' if P1 else 'PROBE_ASSOCIATED' if P2 else 'NOT_REPRODUCED' if all(r['returncode']==0 for r in rows) else 'MIXED_UNKNOWN'
assert classification=='PROOF_ASSOCIATED' and off_ok and stable
gate=dict(utc=datetime.now(timezone.utc).isoformat(),status='QUALIFIED_POSITIVE_WITNESSES_ONLY_NO_PROOF_ADAPTER',adapter=copy['derived'],adapter_sha256=copy['derived_sha256'],ready_for_separately_registered_fresh_positive_control=True,no_natural_runs_yet=True,unchecked_UNSAT_never_impossibility=True,checked_SAT_model_and_original_word_rule_path_required=True,proof_logging_on_still_blocked=True,E747_runtime_gate_unchanged=True,platform_repetitions_not_general_security_or_cancellation_proof=True)
dump(Path('results/E748/v1/backend_gate.json'),gate)
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',P1='PASS' if P1 else 'FAIL',P2='PASS' if P2 else 'FAIL',classification=classification,repetitions_stable=stable,subprocesses=8,sourcefree_case_runs=72,underlying_unique_cases=9,full_map_queries=280,accepted_key_instances=96,underlying_unique_reference_keys=12,SAT_models_checked=models,solver_answers_checked=queries,key_paths_checked=paths,cells=cellchecks,backend_no_proof_gate=True,exact_low_level_crash_cause_unknown=True,producer_or_backend_imports=False,proof_checking_not_claimed=True,no_natural_or_native_run=True)
p=Path('results/E748/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)
