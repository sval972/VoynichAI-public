from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
p=load('data/metadata/LR097_preregistration.json');verify_bindings(p['bindings'])
files=sorted(Path('literature/raw/LR097').glob('*.json'));assert len(files)==4
records=[load(f) for f in files];args=[d['args'] for d in records]
assert [q['q'] for a in args for q in a.get('search_query',[])]==p['queries']
opens=sum(len(a.get('open',[])) for a in args);finds=sum(len(a.get('find',[])) for a in args)
assert opens==3 and finds==1 and opens+finds==4
assert all(not a.get('screenshot') and not a.get('image_query') for a in args)
assert 'Science and Literature at the Crossroads' in records[2]['result']
assert 'reCAPTCHA' in records[1]['result']
assert 'Total lines: 0' in records[3]['result']
assert 'Number of pages: 1' in records[3]['result']
out=Path('results/LR097/v1');assert not out.exists();out.mkdir(parents=True)
dump(out/'documentary_audit.json',dict(all_complete=True,queries=2,explicit_opens=opens,same_page_locator=finds,
    conservative_text_retrievals=opens+finds,target_primary_publication_identity='NOTREADY',
    full_target_article_read=False,qualified_literal_caption_sources=0,
    frozen_visual_observations_unchanged=True,secondary_narrative_not_adopted=True,
    managed_tool_representations_only=True,no_image_or_direct_HTTP_request=True,
    raw_hashes={f.as_posix():sha(f) for f in files},scope_closed=True))
dump(Path('results/LR097/retention_validation.json'),load(out/'documentary_audit.json'))
b=dict(p['bindings']);b.update({f.as_posix():sha(f) for f in files})
dump(Path('data/metadata/LR097_documentary_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),bindings=b))
note='LR097 namedarticle identity/fulltext NOTREADY:owner/secondaryvenue conflict and separate2006chapter keptdistinct; PMCchallenge/emptyPDFtext preserved. 2queries/4conservativeretrievals CLOSED; no captiontruth or visualchange.'
print(seal('LR097','reports/LR097_NAMED_HERBAL_DESIGN_ARTICLE_REPORT.md',note,[f.as_posix() for f in files],
    'Named primary-source readiness with unresolved bibliography/access, no adopted secondary technical claim or caption ground truth',b))
