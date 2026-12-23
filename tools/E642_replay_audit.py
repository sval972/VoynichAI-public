"""Counter and literal proof audit; no decision-engine/harness import."""
from pathlib import Path
import time,gzip,json,collections
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E642_completed_walk import limits,compare_completed
from src.statistics.sparse_refutation_verifier import verify_sparse_negative

def records(paths):
    for path in paths:
        with gzip.open(path,'rt',encoding='utf8') as f:
            for line in f:yield json.loads(line)

def audit(kind):
    p=load('data/metadata/E642_preregistration.json');verify_bindings(p['bindings']);freeze='qualification_output' if kind=='QUAL' else 'native_output';verify_bindings(load('data/metadata/E642_'+freeze+'_freeze.json')['bindings']);check_guard('E642_COUNTER_BOUNDED_QUALIFICATION_REPLAY' if kind=='QUAL' else 'E642_COUNTER_BOUNDED_NATIVE_REPLAY');out=Path('results/E642/v1')/kind;summary=load(out/'summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['fixtures']==60 and 'Ran 60 tests' in (out/'fixtures.txt').read_text(encoding='utf8');start=time.monotonic();lookup={}
    if kind=='QUAL':
        for path in load('results/E637/v1/summary.json')['batches']:
            for c in records([path]):
                for K in ['0','1']:
                    if c['results_by_K'][K]['status']=='IMPOSSIBLE':lookup[(c['case_id'],int(K))]=dict(old=c['results_by_K'][K],spec=c['table_spec'],old_ref=path)
        assert len(lookup)==3673
    else:
        for t in p['native_targets']:
            c,=records([t['source_input_path']]);s=c['spec'];lookup[(t['case_id'],1)]=dict(old=load(t['old_decision_path'])['results_by_K']['1'],spec=dict(unit_inventory=s['unit_inventory'],atom_alphabet=s['atom_alphabet'],groups=c['groups'],max_codeword_length=s['max_codeword_length']),old_ref=t['old_decision_path'])
        assert len(lookup)==20
    counts=collections.Counter();proofs=[];censors=[];n=0
    for record in records(summary['batches']):
        identity=(record['original_case_id'],record['K']);c=lookup.pop(identity);old=c['old'];s=c['spec'];r=record['result'];assert record['old_result_ref']==c['old_ref'] and record['resource_limits']==limits(old) and record['no_old_key_or_word_seed'];counts[r['status']]+=1;n+=1
        if r['status']=='IMPOSSIBLE':
            comparison=compare_completed(old,r);assert comparison['status']=='EXACT_COMPLETED_WALK' and comparison==record['counter_comparison'];v=verify_sparse_negative(**s,result=r,max_expanded_units=record['K'],max_seconds=60);assert v['status']!='INVALID';entry=dict(case_id=record['case_id'],original_case_id=record['original_case_id'],K=record['K'],counter_comparison=comparison,verification=v,confirmed_status='IMPOSSIBLE' if v['status']=='VERIFIED' else 'UNKNOWN_CENSORED',no_parent_negative=True);proofs.append(entry)
        else:
            assert kind=='NATIVE' and r['status']=='UNKNOWN_CENSORED' and r['stop_reason'];censors.append(dict(case_id=record['case_id'],status=r['status'],reason=r['stop_reason']))
        assert time.monotonic()-start<1200
    assert not lookup and n==summary['processed']==(3673 if kind=='QUAL' else 20) and dict(counts)==summary['counts'];confirmed=sum(e['confirmed_status']=='IMPOSSIBLE' for e in proofs);allproofs=confirmed==n
    dump(out/'verified_replay_certificates.json',proofs);dump(out/'censors.json',censors);dump(out/'independent_certificate_replay_audit.json',dict(status='pass_exact_walk_and_literal_certificates' if allproofs else 'pass_preserved_replay_or_verification_censors',P1=True,P2=True,P3=True,P4=True,P5=True,all_complete=allproofs if kind=='QUAL' else True,kind=kind,questions=n,fixtures=60,confirmed_negatives=confirmed,counts=dict(counts),censors=len(censors),all_completed_counters_identical=True,no_additional_accepted_search_step=True,no_adapter_decision_engine_or_harness_import=True,no_parent_negative=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_COUNTER_BOUNDED_REPLAY',kind=kind,questions=n,confirmed=confirmed));assert kind!='QUAL' or allproofs
