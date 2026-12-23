from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E532_pipeline_v3_qualification_binding.json')['bindings']);verify_bindings(load('data/metadata/E532_pipeline_v3_qualification_output_binding.json')['bindings']);out=Path('results/E532/qualification_v3');summary=load(out/'summary.json');assert summary['cases']==8 and summary['network_requests']==0;payload=bytes(range(16));checked=0;complete=0
for case in sorted(p for p in out.iterdir() if p.is_dir()):
    folder=Path('cache/E532_pipeline_qualification')/case.name;raw=folder/'raw';derivation=load(folder/'derivation.json');original=Path('tools/download_E532_images_v3.py').read_text(encoding='utf8');assert derivation['production_source_sha256']==sha('tools/download_E532_images_v3.py')
    for old,new in derivation['path_replacements_only'].items():original=original.replace(old,new)
    assert (folder/'driver.py').read_text(encoding='utf8')==original and sha(folder/'driver.py')==derivation['driver_sha256']
    for receipt in (case/'chunk_receipts').glob('*.json'):
        r=load(receipt);path=Path(r['raw_path']);assert path.resolve().is_relative_to(raw.resolve());body=path.read_bytes();assert body==payload[r['start']:r['end']+1] and len(body)==r['bytes'] and hashlib.sha256(body).hexdigest()==r['sha256'];checked+=1
    manifest=case/'ready_source_manifest.json'
    if manifest.exists():
        m=load(manifest);assert m['bytes']==16 and m['md5']==hashlib.md5(payload).hexdigest() and m['sha256']==hashlib.sha256(payload).hexdigest() and Path(m['raw_path']).read_bytes()==payload;assert [r['index'] for r in m['chunks']]==[0,1,2,3];complete+=1
    if case.name in ['explicit_stop','orphan_refusal']:assert not manifest.exists()
progress=load(out/'case_progress.json');assert len(progress)==8 and complete==4
for row in progress:
    if row['fault']=='BAD_RANGE':assert row['run']['reason']=='NONTRANSPORT_INTEGRITY_EXCEPTION'
    if row['fault']=='SHORT_ALWAYS':assert row['run']['reason']=='NETWORK_RANGE_OR_INTEGRITY_EXCEPTION'
assert any(r['error'] is not None and r['case']=='orphan_refusal' for r in progress)
dump(out/'independent_driver_checkpoint_audit.json',dict(status='pass',driver_cases=8,complete_fixture_sources=complete,complete_receipts_checked=checked,source_bytes_per_case=16,production_derivative_only_paths_changed=True,no_network_or_native_source=True,partial_and_orphan_preservation_checked=True))
