from pathlib import Path
import sys,hashlib,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E532_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E532_output_binding_v1.json')['bindings']);o=Path('results/E532/v1');m=load(o/'ready_source_manifest.json');assert m['status']=='VERIFIED_COMPRESSED_SOURCE_ONLY' and m['bytes']==p['file']['size'] and 'md5:'+m['md5']==p['file']['checksum'];position=0;md5=hashlib.md5();sha256=hashlib.sha256()
for index,r in enumerate(m['chunks']):
 assert r['index']==index and r['start']==position and r['end']==min(p['file']['size']-1,position+p['chunk_bytes']-1);headers={k.lower():v for k,v in r['response_headers'].items()};assert r['HTTP_status']==206 and headers['content-range']==f"bytes {r['start']}-{r['end']}/{p['file']['size']}";body=Path(r['raw_path']).read_bytes();assert len(body)==r['end']-r['start']+1 and hashlib.sha256(body).hexdigest()==r['sha256'];md5.update(body);sha256.update(body);position=r['end']+1
assert position==p['file']['size'] and md5.hexdigest()==m['md5'] and sha256.hexdigest()==m['sha256'];full=Path(m['raw_path']);assert full.stat().st_size==position and sha(full)==m['sha256'];dump(o/'independent_chunk_full_source_audit.json',dict(status='pass',chunks=len(m['chunks']),bytes=position,MD5_matches_published=True,SHA256_matches_assembled_and_chunks=True,no_new_requests_archive_or_native_pixel_decoding=True,raw_binaries_retained_locally_not_staged_in_Git=True))
