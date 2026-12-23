from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E532_final_audit_code_binding_v3.json')['bindings']);p=load('data/metadata/E532_preregistration_v3.json');verify_bindings(p['bindings']);freeze=load('data/metadata/E532_output_binding_v3.json');verify_bindings(freeze['bindings']);check_guard(freeze['completed_source_guard']);out=Path('results/E532/v3');m=load(out/'ready_source_manifest.json');assert m['status']=='VERIFIED_COMPRESSED_SOURCE_ONLY' and m['acquisition_version']==3 and m['source_URL']==p['file']['links']['self'] and m['published_checksum']==p['file']['checksum'] and m['bytes']==p['file']['size'];position=0;md5=hashlib.md5();sha256=hashlib.sha256();paths=set();root=Path('data/raw/E532_image_bundle').resolve()
for index,r in enumerate(m['chunks']):
    assert type(r['index']) is int and r['index']==index and type(r['start']) is int and r['start']==position and type(r['end']) is int
    if index<len(p['prefix_chunks']):assert r==p['prefix_chunks'][index];expected_end=r['end']
    else:expected_end=min(p['file']['size']-1,position+1048576-1);assert r==load(out/f'chunk_receipts/chunk_{index:04d}.json')
    assert r['end']==expected_end and r['HTTP_status']==206 and r['request_url']==p['file']['links']['self'];headers={k.lower():v for k,v in r['response_headers'].items()};assert headers['content-range']==f'bytes {position}-{expected_end}/{p["file"]["size"]}' and headers.get('content-encoding','identity').lower()=='identity'
    if 'content-length' in headers:assert int(headers['content-length'])==expected_end-position+1
    path=Path(r['raw_path']);resolved=path.resolve();assert resolved.is_relative_to(root) and resolved not in paths;paths.add(resolved);assert path.stat().st_size==r['bytes']==expected_end-position+1;digest=hashlib.sha256();nbytes=0
    with path.open('rb') as f:
        while True:
            block=f.read(1048576)
            if not block:break
            digest.update(block);md5.update(block);sha256.update(block);nbytes+=len(block)
    assert digest.hexdigest()==r['sha256'] and nbytes==r['bytes'];position=expected_end+1
assert position==p['file']['size'] and md5.hexdigest()==m['md5']==p['file']['checksum'].removeprefix('md5:') and sha256.hexdigest()==m['sha256'];full=Path(m['raw_path']);assert full.resolve().is_relative_to(root) and full.stat().st_size==position;whole_md5=hashlib.md5();whole_sha=hashlib.sha256()
with full.open('rb') as f:
    assert f.read(1048576)==Path('data/raw/E531_image_archive_probe/bytes_0_1048575.bin').read_bytes();f.seek(0)
    while True:
        block=f.read(1048576)
        if not block:break
        whole_md5.update(block);whole_sha.update(block)
assert whole_md5.hexdigest()==m['md5'] and whole_sha.hexdigest()==m['sha256']
dump(out/'independent_chunk_full_source_audit.json',dict(status='pass',bytes=position,chunks=len(m['chunks']),published_MD5_matches_chunks_and_assembled_file=True,SHA256_matches_chunks_and_assembled_file=True,first_probe_matches=True,raw_binaries_locally_preserved_not_staged=True,no_network_archive_or_native_pixel_decode=True,independent_range_and_stream_replay=True))
