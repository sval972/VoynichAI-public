from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E640_preregistration.json')['bindings']);source=Path('tools/verify_E633_boolean_qualification.py');target=Path('tools/verify_E640_refutation_qualification.py');assert not target.exists();s=source.read_text(encoding='utf8');changes=[]
def replace(old,new):
    global s
    assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new);changes.append(dict(old=old,new=new))
replace('from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard','from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard\nfrom src.statistics.finite_support_refutation_verifier import verify_refutation')
replace("for n in ['preregistration','output_freeze']:","for n in ['preregistration','code_freeze','output_freeze','audit_method_freeze']:")
s=s.replace('E633','E640');changes.append(dict(global_identifier_replacement=['E633','E640']))
replace('E640_SOURCEFREE_BOOLEAN_QUALIFICATION','E640_SOURCEFREE_REFUTATION_QUALIFICATION')
replace('processed=0;positive=0;','processed=0;positive=0;proofs=0;proofnodes=0;')
replace("else:assert r['witness'] is None and r['negative_certificate']","""else:
            assert r['witness'] is None and r['negative_certificate'] and r['refutation'] is not None
            checked=verify_refutation(**s,refutation=r['refutation'],max_seconds=60)
            assert checked['status']=='VERIFIED',(c['case_id'],checked)
            proofs+=1;proofnodes+=checked['checked_nodes']""")
replace("'Ran 13 tests' in (out/'fixtures.stderr.txt')","'Ran 30 tests' in (out/'fixtures.txt')")
replace("fixtures=13,counts=dict(counts)","fixtures=30,negative_proofs_verified=proofs,refutation_nodes_checked=proofnodes,counts=dict(counts)")
replace('no_table_engine_or_producer_import=True','no_table_engine_or_producer_import=True,literal_refutation_verifier_only=True')
replace('assert processed==summary[\'processed\']==69792',"assert proofs==summary['negative_proofs']==14987 and proofnodes==summary['refutation_nodes'];assert processed==summary['processed']==69792")
target.write_text(s,encoding='utf8');dump(Path('data/metadata/E640_audit_derivation_receipt.json'),dict(source=source.as_posix(),source_sha256=sha(source),target=target.as_posix(),target_sha256=sha(target),changes=changes,no_decision_engine_import=True));print(dict(derived=target.as_posix()))
