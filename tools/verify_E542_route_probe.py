from pathlib import Path
from urllib.parse import urljoin,urlsplit
from html import unescape
import sys,re,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E542_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E542_output_binding_v1.json')['bindings']);o=Path('results/E542/v1');records=load(o/'request_receipts.json');assert 1<=len(records)<=5;good=0
for row in records:
    if 'raw_path' in row:
        raw=Path(row['raw_path']).read_bytes();assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
    if row['requested_range'] is not None and row['status']=='COMPLETE_BODY':
        a,b=row['requested_range'];headers={k.lower():v for k,v in row['response_headers'].items()};assert row['HTTP_status']==206 and headers['content-range']==f'bytes {a}-{b}/{p["source_size"]}' and row['bytes']==b-a+1 and row['sha256']==p['expected_range_sha256'][str(a)] and headers.get('content-encoding','identity')=='identity';good+=1
page=records[0];discovery=load(o/'published_link_discovery.json')
if page['status']=='COMPLETE_BODY':
    text=Path(page['raw_path']).read_text(encoding='utf8');assert p['published_md5'] in text;links=set()
    for href in re.findall(r'<a\b[^>]*\bhref\s*=\s*[\"\x27]([^\"\x27]+)[\"\x27]',text,re.I):
        url=urljoin(p['record_URL'],unescape(href));q=urlsplit(url)
        if q.scheme=='https' and q.netloc=='zenodo.org' and q.path==p['allowed_direct_path'] and q.query in ['', 'download=1'] and not q.fragment:links.add(url)
    assert sorted(links)==discovery['accepted_links']
s=load(o/'summary.json');direct=[r for r in records if r['identity'].endswith('_DIRECT')];assert s['P1_direct_bytes_exact']==(len(direct)==2 and all(r['status']=='COMPLETE_BODY' for r in direct))
for row in s['pairs']:
    i=row['range_index'];a=next((r for r in records if r['identity']==f'RANGE_{i}_API'),None);d=next((r for r in records if r['identity']==f'RANGE_{i}_DIRECT'),None);complete=bool(a and d and a['status']==d['status']=='COMPLETE_BODY');assert row['both_complete']==complete
    if complete:assert row['direct_seconds']==d['seconds'] and row['API_seconds']==a['seconds'] and row['direct_under_half_API']==(d['seconds']<a['seconds']/2)
assert s['P2']==('SUPPORTED' if all(r['both_complete'] and r['direct_under_half_API'] for r in s['pairs']) else 'FAIL' if all(r['both_complete'] for r in s['pairs']) else 'UNRESOLVED_INCOMPLETE_PAIRS')
dump(o/'independent_route_byte_audit.json',dict(status='pass',requests=len(records),complete_exact_range_bodies=good,HTML_discovery_independently_checked=True,no_archive_or_native_pixel_decode=True,full_source_checksum_still_required=True))
