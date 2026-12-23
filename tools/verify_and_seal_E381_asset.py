from pathlib import Path
import sys,re
from urllib.parse import urljoin
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E381_preregistration.json');verify_bindings(reg['bindings']);check_guard('E381_advertised_asset_acquisition_v1')
r=load('results/E381/acquisition_receipt.json');pred=load('results/E381/predictions.json')
assert r['success'] and r['status']==200 and r['requests']==1 and r['views']==r['retries']==0 and r['bytes']==346544 and r['body_within_cap'] and sha(r['path'])==r['sha256']
assert r['actual_size']==[374,600] and r['pixels']==224400<reg['min_additional_pixels']==955200
assert pred==dict(A1='PENDING_RETENTION',A2='PASS',A3='FAIL',content_readability='UNKNOWN',original_master_resolution='UNKNOWN')
with Image.open(r['path']) as im:assert list(im.size)==[374,600] and im.format=='JPEG'
text=Path('literature/raw/LR041/first_folio_metadata.html').read_text(encoding='utf8')
base=re.search(r'<base href="([^"]+)"',text).group(1);images=re.findall(r"<img src='(icaimages/8/m873\.001r[a-i]?\.jpg)'",text)
assert images[0:2]==['icaimages/8/m873.001r.jpg','icaimages/8/m873.001ra.jpg'] and urljoin(base,images[1])==reg['advertised_url']==r['requested_url']==r['final_url']
R=Path('results/E381/v1');assert not R.exists();R.mkdir()
dump(R/'retention_validation.json',dict(status='pass',final_predictions=dict(A1='PASS',A2='PASS',A3='FAIL'),source_advertised_first_asset_preserved=True,actual_pixels=224400,primary_pixels=238800,size_target=955200,original_master_and_content_unknown=True,no_views_or_other_variant_probes=True))
report='reports/E381_ADVERTISED_KNOWN_FOLIO_ASSET_REPORT.md';assert all('**'+x+'.**' in Path(report).read_text(encoding='utf8') for x in ('Question','Approach','Findings','Limitations','Next step'))
bindings=dict(reg['bindings']);bindings['data/metadata/E381_preregistration.json']=sha('data/metadata/E381_preregistration.json')
note='E381 first advertised M.873extraasset:A1/A2PASS,A3FAIL. One200JPEG374x600/224400pixels versus955200target;0views/clean guard. Metadata does not certify depicted content/effective letter resolution/master. Primary source/UNKNOWN preserved; no b–iprobes. Next only separately frozen existing-asset content check if useful.'
print(dict(status='sealed',paths=seal('E381',report,note,[r['path']],'First source-advertised knownfolio auxiliary metadata, failed fixed raw-size target',bindings)))
