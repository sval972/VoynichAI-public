from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','source_freeze']:verify_bindings(load('data/metadata/LR073_'+n+'.json')['bindings'])
p=load('data/metadata/LR073_preregistration.json');r=load('literature/raw/LR073_keith_metadata_search.json');s=load('results/LR073/metadata_identity_screen.json')
assert len(r['request']['search_query'])==4 and r['request']['search_query']==p['fixed_queries']
assert s['queries']==4 and all(s[x]==0 for x in ['primary_opens','text_finds','images','manuscript_leaf_requests'])
for h in s['near_hits']:assert h['id'] in json.dumps(r)
assert s['no_claim_book_unavailable'] and s['no_new_leaf_admitted']
dump(Path('results/LR073/independent_source_receipt_audit.json'),dict(status='pass_bounded_metadata_receipts',P1=True,P2=True,P3=True,P4=True,P5=True,queries=4,opens=0,finds=0,images=0,exact_target_retrieved=False,no_native_shape_or_language_inference=True))
print(dict(status='AUDITED',queries=4,opens=0,images=0))
