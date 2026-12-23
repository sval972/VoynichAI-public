from pathlib import Path
import sys,hashlib,urllib.parse
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for path in ['data/metadata/E568_acquisition_binding.json','data/metadata/E568_acquisition_output_freeze.json']:verify_bindings(load(path)['bindings'])
check_guard('E568_TWO_RAW_FILES_CHECKPOINTED_ACQUISITION');p=load('data/metadata/E568_acquisition_binding.json');summary=load('results/E568/acquisition_summary.json');assert summary['status']=='BOTH_COMPLETE' and len(summary['rows'])==2;total=0;requests=0;rows=[]
for spec,row in zip(p['sources'],summary['rows']):
    assert spec['identity']==row['identity'];m=load(row['manifest']);assert len(m['chunks'])==len(spec['plan']);position=0;s256=hashlib.sha256();md5=hashlib.md5()
    with Path(m['raw_path']).open('rb') as full:
        for q,r in zip(spec['plan'],m['chunks']):
            assert r['index']==q['index'] and r['start']==q['start']==position and r['end']==q['end'];position=r['end']+1;data=Path(r['raw_path']).read_bytes();assert len(data)==r['bytes']==r['end']-r['start']+1 and full.read(len(data))==data and hashlib.sha256(data).hexdigest()==r['sha256'];s256.update(data);md5.update(data);h=r['response_headers'];request=r['request_headers'];assert r['HTTP_status']==206 and h['Content-Range']==f"bytes {r['start']}-{r['end']}/{spec['total_bytes']}" and int(h['Content-Length'])==len(data) and h['Last-Modified']==spec['last_modified'] and request['If-Range']==request['If-Unmodified-Since']==spec['last_modified'];u=urllib.parse.urlsplit(r['final_URL']);assert u.hostname=='drive.usercontent.google.com' and urllib.parse.parse_qs(u.query)=={'id':[spec['doc_id']],'export':['download']};requests+=1
        assert not full.read(1)
    with Path(m['raw_path']).open('rb') as full:prefix=full.read(65536)
    assert position==spec['total_bytes']==m['bytes'] and prefix==Path(spec['old_prefix']).read_bytes() and s256.hexdigest()==m['sha256'] and md5.hexdigest()==m['computed_MD5_not_external_verification'];total+=position;rows.append(dict(identity=spec['identity'],bytes=position,SHA256=s256.hexdigest(),chunks=len(m['chunks'])))
assert requests==p['max_logical_requests'];dump(Path('results/E568/independent_acquisition_audit.json'),dict(status='pass_two_full_local_sources_and_conditional_range_accounting',P2=True,sources=rows,total_bytes=total,logical_full_range_requests=requests,no_external_published_checksum=True,no_new_pixels=True));print(dict(status='pass',bytes=total,requests=requests))
