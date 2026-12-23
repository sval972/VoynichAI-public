from pathlib import Path
from datetime import datetime,timezone
import json
R=Path(__file__).resolve().parents[1];base='literature/notes/LR140';read=lambda p:json.loads((R/p).read_text())
n=read(base+'/node_00.json');assert not n['metadata_ready'] and n['chosen_index'] is None and n['links']==[]
call=dict(kind='initial',args=read(base+'/01_initial_intent.json')['args'],intent=base+'/01_initial_intent.json',return_=base+'/01_initial_return.json');call['return']=call.pop('return_')
l=dict(utc=datetime.now(timezone.utc).isoformat(),calls=[call],nodes=[base+'/node_00.json'],anchors=n['anchors'],gates=dict(P1='NOT_READY_GENERIC_JAVASCRIPT_SHELL_ONLY',P2='NOT_READY_NO_CATALOGUE_NAVIGATION',complete_encoder='NOT_READY',witness_identity='UNVERIFIED'),old_failed_routes_closed=True,no_witness_merge=True,no_language_key_claim=True,initial_URL_is_explicit_root_hypothesis=True,no_absence_claim=True)
x=dict(managed_calls=1,child_actions=0,search_queries=0,ordinary_GETs=0,image_views=0,explicit_OCR=0,protected_body_reads=0,new_native_images=0,object_downloads=0,form_submissions=0,rule_argument_adoption=0,pristine_claim=False,actual_managed_return_exposure='Only generic CONTENTdm/JavaScript-required shell, three source lines. No collection, manuscript, image, historical rule body or origin-server HTTP entity acquired.',JavaScript_or_assets_executed=False,no_browser_profile_created=True,LR139_fixture_previously_exposed_DEVELOPMENT=True)
for path,value in [(base+'/call_and_node_ledger.json',l),('data/metadata/LR140_exposure_log.json',x)]:
    with (R/path).open('x',encoding='utf8') as f:json.dump(value,f,indent=2);f.write('\n')
print('LR140 closed at shell;one initial call/zero children, metadata/navigation NOT_READY')
