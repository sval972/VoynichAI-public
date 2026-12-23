from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/LR039_scope_registration.json');selected=[];bindings={}
for page in reg['selected_pages']:
    receipt=f'literature/raw/LR039/metadata_request_page{page["printed"]}.json';r=load(receipt);bindings[receipt]=sha(receipt)
    if r.get('status')!=200 or not r.get('within_cap'):continue
    assert sha(r['path'])==r['sha256'];bindings[r['path']]=r['sha256'];body=load(r['path']);pages=body['query']['pages'];assert len(pages)==1
    data=next(iter(pages.values()));assert data['title'].endswith('1897 - tome 58.djvu');info=data['imageinfo'][0];meta=info['extmetadata']
    assert 'Public domain' in meta['LicenseShortName']['value'] or 'Public domain' in meta.get('UsageTerms',{}).get('value','')
    url=info['thumburl'];assert '/page'+str(page['scan'])+'-' in url and url.startswith('https://thumb.wikimedia.org/')
    selected.append(dict(printed=page['printed'],scan=page['scan'],advertised_url=url,provider_size=[info['thumbwidth'],info['thumbheight']],file_page=info['descriptionurl'],rights_metadata=meta))
out=Path('data/metadata/LR039_preview_url_freeze.json');assert not out.exists()
dump(out,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings=bindings,scope_sha256=sha('data/metadata/LR039_scope_registration.json'),selected_previews=selected,not_pixel_observation=True,no_metadata_retries=True))
print(dict(previews_frozen=len(selected),missing_pages=[p['printed'] for p in reg['selected_pages'] if p['printed'] not in [s['printed'] for s in selected]]))
