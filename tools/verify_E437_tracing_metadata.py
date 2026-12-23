from pathlib import Path
import sys,hashlib,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E437_preregistration.json');f=load('data/metadata/E437_completed_acquisition_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);o=Path('results/E437/v1');assert not (o/'independent_acquisition_audit.json').exists();summary=load(o/'producer_summary.json');rows=load(o/'receipts.json');assert len(rows)==summary['requests']<=2;total=0;checked=[]
for r,item in zip(rows,p['selected_files']):
    assert r['path']==item['path'] and r['url']==item['url'] and r['redirects']<=2;path=Path(r['raw_path']) if r['status']=='pass' else Path(r['raw_partial_path']);data=path.read_bytes() if path.exists() else b'';assert len(data)==r['received_bytes'];total+=len(data)
    if r['status']=='pass':
        header=('blob '+str(len(data))+'\0').encode('ascii');digest=hashlib.sha1(header+data).hexdigest();assert len(data)==item['size'] and digest==item['git_blob_sha1']==r['git_blob_sha1'] and hashlib.sha256(data).hexdigest()==r['sha256'] and r['HTTP_status']==200;record=dict(path=r['path'],bytes=len(data),advertised_blob_exact=True)
        if r['path'].endswith('.py'):nodes=sum(1 for _ in ast.walk(ast.parse(data.decode('utf8'))));assert nodes==r['static_AST_nodes'];record['static_AST_nodes']=nodes
        checked.append(record)
    else:assert r['status']=='incomplete' and 'error' in r;assert r['partial_sha256']==(sha(path) if path.exists() else None)
assert total==summary['total_received_bytes']<=p['maximum_total_bytes'];assert sum(r['status']=='pass' for r in rows)==summary['completed_files'];full=summary['status']=='pass';assert full==(len(rows)==2 and all(r['status']=='pass' for r in rows));assert not list(Path('data/raw/E437_tracing_metadata').rglob('*.partial')) if full else True
stderr=(o/'fixtures.stderr.txt').read_text(encoding='utf8');assert 'Ran 6 tests' in stderr and '\nOK\n' in stderr;guard=load('logs/storage_resume_2026_10_03/E437_TRACING_METADATA_guard.json');assert not guard['storage_events'] and not guard['stop_reason'];assert guard['worker_returncode']==0 if full else guard['worker_returncode']!=0
verify_bindings(f['bindings']);dump(o/'independent_acquisition_audit.json',dict(status='pass' if full else 'pass_preserved_incomplete_acquisition',G1='PASS',G2='PASS_EXACT_2_BLOBS' if full else 'INCOMPLETE',G4='PASS_SCOPED_HASH_TRANSFER_AST',files_checked=checked,requests=len(rows),total_received_bytes=total,source_commit=p['selected_commit'],physical_image_annotation_truth_not_qualified=True,only_fixed_TRAIN_trace_and_transform_tables_no_images_glosses_or_external_code_execution=True));print(load(o/'independent_acquisition_audit.json'))
