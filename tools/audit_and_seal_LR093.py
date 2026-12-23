from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal

p=load('data/metadata/LR093_preregistration.json');verify_bindings(p['bindings'])
raw=sorted(Path('literature/raw/LR093').glob('*.json'));assert len(raw)==3
docs=[load(f) for f in raw];args=[d['args'] for d in docs]
assert sum(len(a.get('search_query',[])) for a in args)==2
assert sum(len(a.get('open',[])) for a in args)==4
assert all(not a.get('image_query') and not a.get('screenshot') for a in args)
source=docs[1]['result'];search=docs[0]['result'];routes=docs[2]['result']
checks={
 'bl_shelfmark':'Egerton MS 747' in source,
 'bl_title':'Tractatus de herbis' in source,
 'bl_language':'Latin' in source,
 'bl_date':'c1280-1350' in source,
 'bl_titled_image_range':'ff. 106v-109r' in source,
 'bl_explicit_manifest':'https://bl.digirati.io/iiif/ark:/81055/vdc_100058663072.0x000001' in source,
 'bl_online_viewing_documented':'Digitised items can be viewed online' in source,
 'bl_text_license_not_image_license':'All text is' in source and 'CC-BY' in source,
 'morgan_excerpt_identity':'Compendium Salernitanum' in search and 'MS M.873' in search,
 'morgan_excerpt_multilingual':'Latin, French, Italian' in search,
 'morgan_direct403':'403' in source and 'Forbidden' in source,
 'old_description_redirect':'Redirected to URL: https://www.bl.uk/collection' in routes,
 'terms_failure':'not accessible via this tool' in routes,
}
assert all(checks.values()),checks
out=Path('results/LR093/v1');assert not out.exists();out.mkdir(parents=True)
dump(out/'documentary_audit.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),
    checks=checks,search_queries=2,page_opens=4,raw_representation_hashes={f.as_posix():sha(f) for f in raw},
    raw_http_bytes_claimed=False,images_requested=0,native_text_opened=False,
    both_candidates_control_not_ready=True,budget_closed=True))
dump(Path('results/LR093/retention_validation.json'),load(out/'documentary_audit.json'))
bindings=dict(p['bindings']);bindings.update({f.as_posix():sha(f) for f in raw})
dump(Path('data/metadata/LR093_documentary_freeze.json'),dict(bindings=bindings,
    utc=datetime.now(timezone.utc).isoformat(),metadata_only=True))
note='LR093 two named herbal leads checked:BL Egerton747 catalogue/manifest route documented; Morgan403 and oldroute redirect preserved. Both captioncontrols NOTREADY, 2queries/4opens CLOSED; explicitBL manifest metadata next.'
print(seal('LR093','reports/LR093_HERBAL_CAPTION_CONTROL_READINESS_REPORT.md',note,
    [f.as_posix() for f in raw], 'Bounded new herbal documentary readiness, no image/semantic anchor or native admission',bindings))
