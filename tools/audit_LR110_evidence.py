"""Independent bounded audit; no producer import or source/network execution."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

root=Path(__file__).resolve().parents[1]
def load(p): return json.loads((root/p).read_text(encoding='utf-8'))
reg=load('data/metadata/LR110_preregistration.json')
for p,h in reg['bindings'].items():
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h, p
files=sorted((root/'literature/notes/LR110').glob('*.json'))
assert len(files)==2
rr=[json.loads(p.read_text(encoding='utf-8')) for p in files]
expected=['site:cudl.lib.cam.ac.uk Emmanuel 70 manifest', 'site:lib.cam.ac.uk "Emmanuel" "70" "IIIF"']
assert [r['args']['search_query'][0]['q'] for r in rr]==expected
assert all(r['utc'].replace(' ','T',1)[:10]>=reg['utc'][:10] for r in rr)
assert sum(len(r['args'].get('search_query',[])) for r in rr)==2
assert all(set(r['args'])=={'search_query','response_length'} for r in rr)
freeze=load('results/LR110/v1/evidence_freeze.json')
for p,b in freeze['bindings'].items():
    assert (root/p).stat().st_size==b['bytes']
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==b['sha256']
# Separate line-scanner reconstructs title/URL pairs without producer regex.
pairs=[]
for line in rr[0]['result'].splitlines():
    if ' (https://' in line and line.endswith(')'):
        title,url=line.rsplit(' (',1); pairs.append((title,url[:-1]))
assert len(pairs)==12
for i,((title,url),row) in enumerate(zip(pairs,freeze['candidates']),1):
    assert (row['rank'],row['title'],row['url'])==(i,title,url)
    assert url.startswith('https://services.cudl.lib.cam.ac.uk/v1/')
    assert '/transcription/' in url or '/translation/' in url
    assert 'MS-EMMANUEL-COLLEGE-00070' not in url
assert len(freeze['candidates'])==len(pairs)
assert rr[1]['result']=='Empty search results\nNo results were found for the provided queries'
assert freeze['P1']=='NOT_READY' and freeze['P2']=='NOT_ASSESSED'
assert freeze['candidate_selected'] is None and freeze['scope_closed']
audit=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',
           P1='NOT_READY',P2='NOT_ASSESSED',queries=2,opens=0,finds=0,
           managed_returns=2,excluded_results=12,source_binding_hashes_checked=True,
           no_protected_body_or_image_reads=True,producer_helpers_imported=False,
           external_peer_review=False,no_general_unavailability_claim=True)
with (root/'results/LR110/v1/independent_audit.json').open('x',encoding='utf-8') as f:
    json.dump(audit,f,indent=2);f.write('\n')
print(json.dumps(audit,indent=2))
