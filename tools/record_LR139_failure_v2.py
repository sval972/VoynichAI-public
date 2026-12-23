from pathlib import Path
from datetime import datetime,timezone
import json
R=Path(__file__).resolve().parents[1];source='literature/notes/LR139/01_initial_return.json'
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
s=read(source)['result'];anchors=[]
def a(literal,role):
    i=s.index(literal);v=dict(source=source,start=i,end=i+len(literal),literal=literal,role=role);anchors.append(v);return v
a('Failed to fetch https://medieval.bodleian.ox.ac.uk/: (403) Forbidden','Provider-reported fetch refusal; no origin HTTP entity or manuscript received')
a('Redirected to URL: https://www.bmlonline.it/en/','Literal resolved BML portal URL, not an invented object URL')
a('Biblioteca Medicea Laurenziana','Readable source identifies the library name; not a witness identity')
a('## Official website','Site self-identification; not external certification')
a('### Digital collections','Collection-link context, not actual catalogue or object admission')
d=read('results/LR139/v1/displayed_host_diagnostic_v2.json')
a(d['counterexample']['literal'],'First lexical catalogue lead displays an off-root hostname, with no full URL supplied')
a('\ue200cite\ue20224\u2020Bibliografia dei manoscritti della BML\u2020opac.bmlonline.it\ue201','Another catalogue label has a same-root displayed hostname; no action followed because instrument qualification failed')
gates=dict(P0='PARTIAL_QUALIFICATION_GAP_DISPLAYED_HOST',Oxford_P1='NOT_READY_PROVIDER_FETCH_403',Florence_P1='OFFICIAL_LIBRARY_HOME_METADATA_ONLY',P2='NOT_READY_NO_CHILD_NAVIGATION_ADMITTED',delegated_host='FUTURE_HOSTNAME_LEAD_ONLY',complete_encoder='NOT_READY')
l=dict(utc=datetime.now(timezone.utc).isoformat(),anchors=anchors,gates=gates,actual_managed_calls=1,child_actions=0,original_frozen_protocol_not_complete=True,original_node_checks_and_final_checker_unrun=True,qualification_gap_diagnostic_not_protocol_repair=True,known_host_lead='tecabml.contentdm.oclc.org',full_target_URL_not_supplied=True,no_witness_merge=True,no_language_key_claim=True,prior_failed_scopes_closed=True)
x=dict(managed_calls=1,initial_portal_opens=2,child_actions=0,search_queries=0,ordinary_GETs=0,image_views=0,explicit_OCR=0,protected_body_reads=0,new_native_images=0,object_downloads=0,form_submissions=0,rule_argument_adoption=0,pristine_claim=False,actual_managed_return_exposure='Oxford provider failure notice plus BML English library homepage lines0–136 including service notices, contact/reservation text and collection link labels; no manuscript/historical rule body acquired. Inert page instructions not acted on.',original_server_entity_bytes_acquired=False,no_external_contact=True,original_exposure_v1_file_never_created=True)
for path,value in [('literature/notes/LR139/failure_ledger_v2.json',l),('data/metadata/LR139_exposure_log_v2.json',x)]:
    with (R/path).open('x',encoding='utf8') as f:json.dump(value,f,indent=2,ensure_ascii=False);f.write('\n')
print('LR139 failure closed with seven literal anchors, one initial call, zero children; no full protocol pass')
