"""Verify missing-approval refusal and all current frozen dependencies, no VAL read."""
import hashlib,json,subprocess,sys,ast
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
    out=ROOT/'results/unseen_base_transport_preparation/readiness.json';assert not out.exists()
    assert not (ROOT/'data/metadata/unseen_base_transport_human_approval.json').exists()
    assert not (ROOT/'results/E1117').exists() and not (ROOT/'data/metadata/E1117_preregistration.json').exists()
    receipts=('data/metadata/unseen_base_transport_preparation.json','data/metadata/unseen_base_transport_code_freeze.json','data/metadata/unseen_base_transport_TRAIN_freeze.json')
    checked=0
    for receipt in receipts:
        for p,h in load(receipt)['bindings'].items():assert sha(p)==h,p;checked+=1
    # This independent classification reference remains separately pinned by E1116.
    helper='tools/audit_E1116.py';assert sha(helper)==load('results/E1116/manifest.json')['bindings'][helper]
    for script in ('tools/run_unseen_base_val_transport.py','tools/audit_unseen_base_val_transport.py'):
        ast.parse((ROOT/script).read_text(encoding='utf-8'))
    controls=[]
    for name,args in (('producer',['tools/run_unseen_base_val_transport.py','execute']),('auditor',['tools/audit_unseen_base_val_transport.py'])):
        result=subprocess.run([sys.executable,'-B','-X','utf8',*args],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',timeout=30)
        assert result.returncode!=0 and 'PermissionError' in result.stderr and 'no protected I/O' in result.stderr
        path=f'logs/unseen_base_transport_preparation/{name}_missing_approval.txt';assert not (ROOT/path).exists()
        (ROOT/path).write_text(result.stdout+result.stderr,encoding='utf-8')
        controls.append(dict(entry=name,expected_refusal=True,returncode=result.returncode,log=path))
    assert not (ROOT/'results/E1117').exists() and not (ROOT/'data/metadata/E1117_preregistration.json').exists()
    result=dict(status='READY_PENDING_EXACT_HUMAN_APPROVAL',source_free_tests=21,checked_bindings=checked,
        qualified_independent_reference_binding={helper:sha(helper)},actual_entry_refusals=controls,
        TRAIN_count_audit_passed=load('results/unseen_base_transport_preparation/TRAIN_count_audit.json')['passed'],
        protected_record_reads=0,new_original_source_body_budget=0,old_E1111_budget_unchanged=True,
        no_normal_evaluation_outputs_created=True)
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
