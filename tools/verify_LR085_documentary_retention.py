from pathlib import Path
from hashlib import sha256
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR085_preregistration.json')['bindings']);verify_bindings(load('data/metadata/LR085_documentary_output_freeze.json')['bindings']);verify_bindings(load('data/metadata/LR085_audit_code_freeze.json')['bindings'])
out=Path('results/LR085/v1');r=load(out/'tool_representation_retention.json');q=o=0
for x in r['records']:
    b=Path(x['path']).read_bytes();assert len(b)==x['bytes'] and sha256(b).hexdigest()==x['sha256'];v=json.loads(b);q+=len(v['args'].get('search_query',[]));o+=len(v['args'].get('open',[]));assert isinstance(v['result'],str)
assert (q,o)==(2,3) and q<=4 and o<=4 and r['budget_closed'] and r['images_requested']==r['pixels_viewed']==0
a=load('literature/raw/LR085/02_primary_records.json')['result'];b=load('literature/raw/LR085/03_documentary_scope_tail.json')['result'];d=load(out/'selected_documentary_entries.json');assert len(d['entries'])==2
for row in d['entries']:
    assert row['folio']=='05r' and row['documented_greek'] in a and row['documented_greek'] in b
    assert ('1.00'+str(row['slot'])+' '+row['documented_greek']) in b
    assert row['documented_transliteration'] in a and row['documented_dioscorides'] in a
assert 'caption/header locations not independently checked' in d['text_truth_layer'] and not d['taxonomic_truth_supplied'] and not d['complete_index_admitted_as_training_corpus']
assert len(d['conflicts_preserved'])==3 and d['overall']=='DOCUMENTARY_CANDIDATE_FOUND_NOT_IMAGE_CONTROL_READY'
dump(Path('results/LR085/retention_validation.json'),dict(all_complete=True,tool_records=3,queries=2,page_opens=3,selected_documentary_entries=2,images=0,all_returned_representations_hashed=True,original_http_body_claimed=False,caption_pixel_truth_verified=False,no_corpus_or_native_admission=True,budget_closed=True))
print(dict(all_complete=True,documentary_entry_candidate=True,image_control_ready=False))
