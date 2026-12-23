from pathlib import Path
import sys,hashlib,urllib.parse
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for s in ['data/metadata/E562_preregistration.json','data/metadata/E562_output_freeze.json']:verify_bindings(load(s)['bindings'])
check_guard('E562_SINGLE_RAW_OPTICAL_ACQUISITION');p=load('data/metadata/E562_preregistration.json');m=load('results/E562/source_manifest.json');assert len(m['chunks'])==len(p['plan'])==12;position=0;s256=hashlib.sha256();md5=hashlib.md5()
with Path(m['raw_path']).open('rb') as full:
    for q,r in zip(p['plan'],m['chunks']):
        assert r['index']==q['index'] and r['start']==q['start']==position and r['end']==q['end'];position=r['end']+1;data=Path(r['raw_path']).read_bytes();assert len(data)==r['end']-r['start']+1==r['bytes'] and hashlib.sha256(data).hexdigest()==r['sha256'] and full.read(len(data))==data;s256.update(data);md5.update(data);h=r['response_headers'];rh=r['request_headers'];assert r['HTTP_status']==206 and h['Content-Range']==f"bytes {r['start']}-{r['end']}/{p['total_bytes']}" and int(h['Content-Length'])==len(data) and h['Last-Modified']==p['last_modified'] and rh['If-Range']==rh['If-Unmodified-Since']==p['last_modified'];u=urllib.parse.urlsplit(r['final_URL']);assert u.hostname=='drive.usercontent.google.com' and urllib.parse.parse_qs(u.query)=={'id':[p['doc_id']],'export':['download']}
    assert not full.read(1)
assert position==p['total_bytes']==m['bytes'] and s256.hexdigest()==m['sha256'] and md5.hexdigest()==m['computed_MD5_not_external_verification'];old=Path(p['old_prefix']).read_bytes()
with Path(m['raw_path']).open('rb') as f:prefix=f.read(65536)
assert prefix==old;h=load('results/E560/first_headers_and_document_text.json')['source_metadata'][2]['header']['fields'];assert h['strip_offsets'][0]+h['strip_byte_counts'][0]==position and h['width'][0]*h['height'][0]*2==h['strip_byte_counts'][0]
dump(Path('results/E562/independent_full_byte_audit.json'),dict(status='pass_complete_local_bytes_and_conditional_source_accounting',chunks=12,bytes=position,full_SHA256=s256.hexdigest(),old_prefix_exactly_agrees=True,strip_extent_matches_HTTP_total=True,no_external_published_checksum=True,no_native_pixels=True));print(dict(status='pass',bytes=position,chunks=12))
