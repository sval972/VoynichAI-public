from pathlib import Path
from datetime import datetime,timezone
import json
R=Path(__file__).resolve().parents[1];base='literature/notes/LR138'
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
c=read(base+'/candidate_decisions.json');assert c['candidates']==c['selected_candidate_indices']==[]
intent=read(base+'/01_search_intent.json');calls=[dict(kind='search',args=intent['args'],intent=base+'/01_search_intent.json',return_=base+'/01_search_return.json')]
calls[0]['return']=calls[0].pop('return_')
gates=dict(P1='NOT_READY_NO_IDENTIFIED_WITNESS_METADATA',P2='NOT_READY_NO_LITERAL_DELIVERY_POINTER',modern_locator_mapping='UNVERIFIED',institutional_holding_role='UNVERIFIED',operational_encoder='NOT_READY')
l=dict(utc=datetime.now(timezone.utc).isoformat(),candidates=[],selected_candidate_indices=[],calls=calls,anchors=[c['source_anchor']],gates=gates,prior_Archive_edition_lookup_closed=True,no_witness_merge=True,no_author_language_key_claim=True,source_reading_scope='Combined provider no-results notice only; no library record or historical body supplied',no_absence_conclusion=True,per_query_counts_not_inferred=True)
x=dict(search_queries=3,managed_search_calls=1,record_opens=0,ordinary_GETs=0,clicks=0,finds=0,image_views=0,explicit_OCR=0,protected_body_reads=0,new_native_images=0,rule_argument_adoption=0,pristine_claim=False,actual_managed_return_exposure='Only provider no-results notice. No historical source, library record, manuscript/body/image or original origin-server entity acquired.',original_server_entity_bytes_acquired=False)
for path,value in [(base+'/call_and_selection_ledger.json',l),('data/metadata/LR138_exposure_log.json',x)]:
    with (R/path).open('x',encoding='utf8') as f:json.dump(value,f,indent=2);f.write('\n')
print('LR138 metadata/delivery gates NOT_READY, locator/institution role UNVERIFIED; no source-body exposure')
