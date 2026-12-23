from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
p=load('data/metadata/LR096_preregistration.json');verify_bindings(p['bindings'])
raw=Path('literature/raw/LR096/01_exact_folio_searches.json');d=load(raw)
assert [r['q'] for r in d['args']['search_query']]==p['queries']
assert not d['args'].get('open') and not d['args'].get('image_query') and not d['args'].get('screenshot')
text=d['result'];checks={
 'owner_returned':'searcharchives.bl.uk' in text,
 'poster_confounded_folios':'Egerton 747 fol. 66r' in text and 'Latin 6823, fol. 106v' in text,
 'museum_inventory_returned':'opac.museogalileo.it/pdf/856/archivio_riproduzioni.pdf' in text,
 'facsimile_context_returned':'facsimilefinder.com' in text,
 'secondary_blog_exposure':'edukatesg.com' in text,
 'queries_do_not_use_provisional_name':all('orobi' not in q.lower() for q in p['queries'])}
assert all(checks.values()),checks
out=Path('results/LR096/v1');assert not out.exists();out.mkdir(parents=True)
dump(out/'documentary_audit.json',dict(all_complete=True,checks=checks,queries=2,explicit_page_opens=0,
    qualified_literal_caption_sources=0,caption_ground_truth='NOTREADY',
    visual_observations_unchanged=True,raw_representation_sha256=sha(raw),
    raw_http_bytes_claimed=False,no_direct_HTTP_acquisition=True,no_images_or_native_admission=True,
    scope_closed=True))
dump(Path('results/LR096/retention_validation.json'),load(out/'documentary_audit.json'))
bindings=dict(p['bindings']);bindings[raw.as_posix()]=sha(raw)
dump(Path('data/metadata/LR096_documentary_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),bindings=bindings))
note='LR096 two exactfolio queries CLOSED:0qualifying literalcaptions/0opens, shelfmark/folio co-occurrence traps and derivativeexposure retained. E715uncertainreadings unchanged; owner-cited primaryarticle is distinctnextlead, not captiontruth.'
print(seal('LR096','reports/LR096_EXACT_FOLIO_CAPTION_DOCUMENTARY_REPORT.md',note,[raw.as_posix()],
    'Bounded exact-folio documentary search, no admitted literal caption or botanical/native meaning',bindings))
