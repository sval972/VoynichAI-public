"""Retain audited E639literal/parent logic; replace negative search by proof check."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E641_preregistration.json')['bindings']);source=Path('tools/verify_E639_native_sparse.py');target=Path('tools/verify_E641_native_proofs.py');assert not target.exists();s=source.read_text(encoding='utf8');edits=[]
def replace(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b);edits.append(dict(old=a,new=b))
replace('from tools.E639_independent_sparse_oracle import decide_sparse_oracle','from src.statistics.sparse_refutation_verifier import verify_sparse_negative')
replace("for n in ['preregistration','input_freeze','output_freeze','audit_method_freeze']:verify_bindings(load('data/metadata/E639_'+n+'.json')['bindings'])","for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','controls_code_freeze','controls_output_freeze','native_readiness_freeze','native_output_freeze','native_audit_method_freeze']:verify_bindings(load('data/metadata/E641_'+n+'.json')['bindings'])")
replace("for tag in ['E639_INDEPENDENT_ORACLE_QUALIFICATION','E639_ANSWERFREE_NATIVE_PREPARATION','E639_FRESH_NATIVE_SPARSE_SEARCH']:check_guard(tag)","for tag in ['E641_SOURCEFREE_SPARSE_PROOF_QUALIFICATION','E641_INDEPENDENT_SOURCEFREE_SPARSE_PROOF_AUDIT','E641_FRESH_PROOF_SPARSE_CONTROLS','E641_INDEPENDENT_CONTROL_PROOF_AUDIT','E641_FRESH_PROOF_SPARSE_NATIVE']:check_guard(tag)")
replace("p=load('data/metadata/E639_preregistration.json');summary=load('results/E639/v1/SEARCH/summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['processed']==32 and summary['fixtures']==29 and 'Ran 29 tests' in Path('results/E639/v1/SEARCH/fixtures.txt').read_text(encoding='utf8')","p=load('data/metadata/E641_preregistration.json');summary=load('results/E641/v1/NATIVE/summary.json');assert summary['status']=='COMPLETE_EXECUTION' and summary['processed']==32 and summary['fixtures']==54 and 'Ran 54 tests' in Path('results/E641/v1/NATIVE/fixtures.txt').read_text(encoding='utf8')")
replace("out=Path('results/E639/v1/AUDIT')","out=Path('results/E641/v1/AUDIT')")
replace("prior=load('results/E636/v1/VERIFICATION/positive_proofs_AUDIT_DERIVED.json')","prior=load('results/E639/v1/AUDIT/positive_proofs_AUDIT_DERIVED.json')")
s=s.replace('INHERITED_EXACT_E636','INHERITED_EXACT_E639');edits.append(dict(global_label_replacement=['INHERITED_EXACT_E636','INHERITED_EXACT_E639']))
replace("for path,cid in zip(summary['decision_paths'],p['case_ids']):","for path,cid in zip(summary['decision_paths'],[x['case_id'] for x in load('results/E639/v1/INPUT/index.json')]):")
replace("d=load(path);assert d['case_id']==cid and d['no_old_key_or_teacher_seed']","d,=read(path);assert d['case_id']==cid and d['no_old_key_teacher_or_proposed_word_seed']")
replace("a=decide_sparse_oracle(s['unit_inventory'],s['atom_alphabet'],c['groups'],int(K),15,100000);ap=out/'negative_checks'/(cid+'_K'+K+'.json');dump(ap,dict(case_id=cid,K=int(K),independent_result=a,producer_negative_retained=True,no_parent_negative=True));checks.append(ap.as_posix());assert a['status']!='POSSIBLE',(cid,K,'INDEPENDENT_POSITIVE_DISAGREES');entry['independent_status']=a['status'];entry['best_status']='IMPOSSIBLE' if a['status']=='IMPOSSIBLE' else 'UNKNOWN_CENSORED';entry['refs'].append(dict(kind='INDEPENDENT_CHILD_NEGATIVE' if a['status']=='IMPOSSIBLE' else 'UNCONFIRMED_PRODUCER_NEGATIVE',path=ap.as_posix()))","a=verify_sparse_negative(s['unit_inventory'],s['atom_alphabet'],c['groups'],r,max_codeword_length=s['max_codeword_length'],max_expanded_units=int(K),max_seconds=60);ap=out/'negative_checks'/(cid+'_K'+K+'.json');dump(ap,dict(case_id=cid,K=int(K),literal_proof_verification=a,producer_negative_retained=True,no_parent_negative=True));checks.append(ap.as_posix());assert a['status'] in ['VERIFIED','UNKNOWN_CENSORED'],(cid,K,'INVALID_REFUTATION',a);entry['independent_status']=a['status'];entry['best_status']='IMPOSSIBLE' if a['status']=='VERIFIED' else 'UNKNOWN_CENSORED';entry['refs'].append(dict(kind='LITERAL_VERIFIED_CHILD_REFUTATION' if a['status']=='VERIFIED' else 'UNCONFIRMED_PRODUCER_NEGATIVE',path=ap.as_posix()))")
replace('# Prior exact-predicate partial keys can themselves certify a sparse child.','''# Retain exact-predicate E639child rejections separately from fresh proof checks.
previous=load('results/E639/v1/AUDIT/child_answers_AUDIT_DERIVED.json')
for cid in cases:
    for K in ['0','1']:
        if previous[cid][K]['best_status']=='IMPOSSIBLE':
            assert children[cid][K]['best_status']!='POSSIBLE'
            children[cid][K]['best_status']='IMPOSSIBLE'
            children[cid][K]['refs'].append(dict(kind='INHERITED_EXACT_E639_CONFIRMED_CHILD_NEGATIVE',case_id=cid,K=int(K)))
# Prior exact-predicate partial keys can themselves certify a sparse child.''')
replace("status='pass_source_bound_sparse_matrix'","status='pass_source_bound_proof_carrying_sparse_matrix'")
replace('fixtures=29,independent_oracle_qualified_questions=21392','fixtures=54,sourcefree_proof_qualified_questions=21392')
replace('no_adapter_or_bitset_import=True','no_adapter_or_bitset_import=True,no_negative_search=True,literal_refutation_verifier=True,prior_E639_child_negatives_retained=True')
target.write_text(s,encoding='utf8');dump(Path('data/metadata/E641_native_audit_derivation_receipt.json'),dict(source=source.as_posix(),source_sha256=sha(source),target=target.as_posix(),target_sha256=sha(target),edits=edits,negative_search_replaced_by_literal_proof_verifier=True,input_index_remains_E639_frozen=True));print(dict(derived=target.as_posix(),edits=len(edits)))
