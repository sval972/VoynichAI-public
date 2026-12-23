from pathlib import Path
import sys,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E531_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E531_output_binding_v1.json')['bindings']);o=Path('results/E531/v1');receipts=load(o/'transfer_probe_receipts.json');assert [r['method'] for r in receipts]==['HEAD','GET'];r=receipts[1];s=load(o/'summary.json');assert s['status']==r['status'] and s['full_source_checksum_verified']==False and s['long_run_not_started']
if r['status']=='RANGE_PROBE_READY':
 headers={k.lower():v for k,v in r['headers'].items()};assert r['HTTP_status']==206 and headers['content-range']==f"bytes 0-1048575/{p['file']['size']}" and headers.get('content-encoding','identity').lower()=='identity';body=Path(r['raw_path']).read_bytes();assert len(body)==1048576 and sha(r['raw_path'])==r['sha256'];expected=p['file']['size']*r['body_seconds']/len(body);assert math.isclose(expected,r['payload_only_full_duration_seconds'],rel_tol=1e-12) and r['total_request_seconds']>=r['seconds_to_headers'] and r['total_request_seconds']>=r['body_seconds']
elif 'partial_path' in r:assert Path(r['partial_path']).stat().st_size==r['partial_bytes'] and sha(r['partial_path'])==r['partial_sha256']
dump(o/'independent_probe_receipt_audit.json',dict(status='pass',saved_methods=2,range_result=r['status'],probe_integrity_checked=True,no_new_requests_or_archive_decoding=True,full_object_checksum_unverified=True,small_sample_not_sustained_rate=True))
