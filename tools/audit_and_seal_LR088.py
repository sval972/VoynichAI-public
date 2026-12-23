from pathlib import Path
from hashlib import sha256
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
cfg=load('data/metadata/LR088_preregistration.json');verify_bindings(cfg['bindings']);check_guard('LR088_LINKED_GALLICA_HTML')
root=Path('data/raw/external_herbals/LR088_Gallica');rows=json.loads((root/'acquisition.json').read_bytes());assert len(rows)==2
selected=load('results/LR087/v1/selected_documentary_links.json')['selected'];assert cfg['urls']==list(dict.fromkeys(r['resolved_href'] for r in selected))
for i,r in enumerate(rows):
    assert r==json.loads((root/str(i)/'receipt.json').read_bytes())
    assert r['index']==i and r['requested_url']==r['resolved_url']==cfg['urls'][i] and r['attempt']==1 and r['status']==403 and r['complete'] and r['mime']=='text/html'
    b=Path(r['path']).read_bytes();assert len(b)==r['bytes']==int(r['headers']['Content-Length']) and sha256(b).hexdigest()==r['sha256'] and len(b)<=5*1024*1024
    assert r['headers']['Cf-Mitigated']=='challenge' and b'<title>Just a moment...</title>' in b and b'noindex,nofollow' in b
total=sum(r['bytes'] for r in rows);assert total==11281
out=Path('results/LR088');out.mkdir(parents=True,exist_ok=False)
dump(out/'retention_validation.json',dict(all_complete=True,requests=2,http403=2,retained_challenge_html_bytes=total,no_remote_catalogue_body_received=True,script_execution=False,images=0,image_route_or_rights_verified=False,budget_closed=True,no_access_bypass_or_retry=True))
paths=[p.as_posix() for p in root.rglob('*') if p.is_file()]
print(seal('LR088','reports/LR088_GALLICA_METADATA_ACCESS_REPORT.md','LR088twoexplicitGallicaviewerrequestsHTTP403challengeHTML11281bytes retained/independentlyhashed. No cataloguebody/rights/assetroute verified, no execution/bypass/retry/images/nativeexposure; budgetclosed.',paths,'Library access challenge retained, no catalogue absence or botanical inference',cfg['bindings']))
