"""Independent documentary integrity checks for E099; no statistical model."""
from pathlib import Path
import sys,hashlib,json,re
from datetime import datetime
from pypdf import PdfReader
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import prior_checks,dump
J=lambda p:json.loads((root/p).read_text(encoding='utf-8-sig'))
H=lambda p:hashlib.sha256((root/p).read_bytes()).hexdigest()
out=root/'results/E099/v2';pre=J('data/metadata/E099_preregistration.json');assert H(pre['protocol'])==pre['sha256']
for p,h in pre['input_hashes'].items():assert H(p)==h,p
acq=J('data/metadata/E099_acquisition.json');assert len(acq['attempts'])==11
assert len({r['name'] for r in acq['attempts']})==11
n=0
for r in acq['attempts']:
 assert datetime.fromisoformat(pre['frozen_utc'])<datetime.fromisoformat(r['started_utc'])
 b=(root/r['path']).read_bytes();assert len(b)==r['bytes'];assert H(r['path'])==r['sha256'];n+=len(b)
 assert r['pdf']==b.startswith(b'%PDF')
assert n==acq['downloaded_bytes']==17788766 and n<=20_000_000
pages=J('data/processed/E099_source_reading/pages.json');r=PdfReader(root/pages['source']);assert len(r.pages)==len(pages['pages'])==7
assert H(pages['source'])==pages['source_sha256']
for i,p in enumerate(pages['pages']):
 assert p['page']==i+1 and H(p['path'])==p['sha256']
 assert (root/p['path']).read_text(encoding='utf-8')==r.pages[i].extract_text()
a=J('results/E099/v2/anchors.json');assert len(a)==16 and len({x['id'] for x in a})==16
for x in a:
 assert H(x['path'])==x['sha256'];assert (root/x['path']).read_bytes().decode('utf-8')[x['start']:x['end']]==x['text']
for p,h in J('results/E099/v2/artifact_hashes.json').items():assert H(p)==h
s=J('results/E099/v2/discovery.json');assert len(s['queries'])==8 and len(s['web_opens'])==8
pol=J('results/E099/v2/policy_ledger.json');assert {p['id'] for p in pol}=={f'P{i}' for i in range(1,8)}
for p in pol:assert set(p['anchors'])<={x['id'] for x in a}
ready=J('results/E099/v2/readiness.json');assert ready['changed_gates']==[] and ready['gates']['G3']==ready['gates']['G5']=='unknown'
assert not any(ready[x] for x in ['acquisition_ready','interpretation_ready','native_holdout_used','terminal_statistics_run'])
ex=J('results/E099/v2/exposure.json');assert ex['pdf_pages_read']==list(range(1,8)) and ex['visual_pages']==[2,3,4] and not ex['native_voynich_exposure']
assert '## Plain-language explanation' in (root/'reports/E099_BIBLIA_POLICY_REPORT.md').read_text(encoding='utf-8-sig')
prior=prior_checks();assert len(prior)==5785
v=dict(status='pass',verifier_sha256=H('tools/verify_biblia_policy.py'),prior_unique_hash_checks=len(prior),raw_requests=11,raw_bytes=n,pages=7,anchors=16,visual_pages=3,policy_entries=7,scientific_code_changed=False,limits='Integrity and consistency checks do not independently certify paleography or legal scope.')
dump(out/'validation.json',v);print(v)
