from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,re
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
f=load('results/LR113/v1/frontmatter_freeze.json');acq=load('results/LR113/v1/acquisition_freeze.json')
assert acq['GETs']==1 and acq['records'][0]['status']==200
body=(root/acq['records'][0]['body_path']).read_bytes();text=body.decode('utf-8',errors='strict')
assert len(body)==1331 and hashlib.sha256(body).hexdigest()==f['entity_sha256']==acq['records'][0]['sha256']
assert f['encoding']['selected']=='utf-8' and text.encode('utf-8')==body
assert len(f['claims'])==6
for c in f['claims']:assert text[c['start']:c['end']]==c['literal'] and text.find(c['literal'])==c['start']
hrefs=re.findall(r'<a href="([^"]+)"',text)
assert hrefs==['admoniti.htm','structur.htm','basis.htm','historia.htm','../notae/capita.htm','../termini/capita.htm']
assert [r['literal_href'] for r in f['links']]==hrefs
expected=['http://www.martinellus.de/snt2/n/'+p for p in hrefs[:4]]+[
 'http://www.martinellus.de/snt2/notae/capita.htm','http://www.martinellus.de/snt2/termini/capita.htm']
assert [r['resolved_url'] for r in f['links']]==expected
assert len(f['unfetched_assets'])==7
assert f['P1']=='NOT_READY_MISSING_SOURCE_BASIS' and f['P2']=='NOT_READY'
assert f['source_basis']=='LINK_PRESENT_TARGET_UNREAD' and f['linked_page_reads']==f['asset_requests']==0
assert 'Schmitz' not in text and '<script' not in text.lower()
guard=load('logs/storage_resume_2026_10_03/LR113_acquire_v1_guard.json')
assert guard['worker_returncode']==0 and guard['stop_reason'] is None and not guard['storage_events']
audit=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',P1=f['P1'],P2=f['P2'],
           qualified_resource_author_frontmatter=True,GETs=1,entity_bytes=1331,literal_spans_checked=6,
           links_checked=6,unfetched_asset_references=7,linked_pages_read=0,source_basis_unread=True,
           source_bytes_and_line_endings_preserved=True,producer_imports=False,external_peer_review=False)
with (root/'results/LR113/v1/independent_audit.json').open('x',encoding='utf-8') as o:json.dump(audit,o,indent=2);o.write('\n')
print(json.dumps(audit,indent=2))
