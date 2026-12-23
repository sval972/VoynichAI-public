from pathlib import Path
from datetime import datetime,timezone
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/LR073_preregistration.json');verify_bindings(p['bindings'])
r=load('literature/raw/LR073_keith_metadata_search.json')
assert r['request']['search_query']==p['fixed_queries']
text=json.dumps(r,ensure_ascii=False)
for s in ['sIMoAAAAYAAJ','RrHejWftO6IC','1903','1905']:assert s in text
screen=Path('results/LR073/metadata_identity_screen.json');assert not screen.exists()
screen.parent.mkdir(parents=True,exist_ok=True)
dump(screen,dict(status='exact_target_not_retrieved',near_hits=[dict(id='sIMoAAAAYAAJ',title='Catalogue of Two Collections of Sanskrit Manuscripts Preserved in the India Office Library',year=1903,reason='India Office rather than Indian Institute; author and publisher metadata differ'),dict(id='RrHejWftO6IC',title='Catalogue of Sanskrit Manuscripts in the Bodleian Library, Volume 2',year=1905,reason='Different year and title; contents not opened')],queries=4,primary_opens=0,text_finds=0,images=0,manuscript_leaf_requests=0,no_claim_book_unavailable=True,no_new_leaf_admitted=True,lead='Keith1903 item44 printedp22 remains unverified'))
f=Path('data/metadata/LR073_source_freeze.json');assert not f.exists()
dump(f,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in ['literature/raw/LR073_keith_metadata_search.json',screen.as_posix()]},queries=4,opens=0,finds=0,images=0,format='Exact parsed tool representation, not raw HTTP or PDF bytes'))
print(dict(status='FROZEN_DOCUMENTARY_LOOKUP',queries=4,exact_target=False))
