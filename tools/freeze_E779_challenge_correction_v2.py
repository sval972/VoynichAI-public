"""Post-result source-quality correction, never modify the frozen v1 result."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
raw='data/raw/external_methods/E779/entity.bin';body=(R/raw).read_bytes();assert sha(raw)=='32ed63159c77e21ee19ca1b9aa3213ccf0218eb59539560b132a8e68ef0e18ea'
old=json.loads((R/'results/E779/v1/independent_audit.json').read_text());assert old['P1']=='PASS_COMPLETE_HTML_ENTITY_ONLY' and old['P2']=='NOT_READY'
anchors=[]
for literal in ['<title>Client Challenge</title>','Please enable JavaScript to proceed.']:
    encoded=literal.encode('utf-8');start=body.index(encoded);anchors.append(dict(source=raw,byte_start=start,byte_end=start+len(encoded),literal=literal,role='Observed response text, not an instruction followed'))
paths=[raw,'data/raw/external_methods/E779/entity.bin.errors.json','results/E779/v1/independent_audit.json','results/E779/v1/admission/summary.json','results/E779/v1/admission/entity_receipt.json','results/E779/v1/admission/entity_audit.json','results/E779/v1/admission/metadata_inventory.json','data/metadata/E779_exposure_log.json','data/metadata/E779_code_freeze.json','tools/E779_html_policy.py','tools/E779_html_reference.py','tools/audit_E779_challenge_correction_v2.py','tools/freeze_E779_challenge_correction_v2.py','logs/storage_resume_2026_10_03/E779_final_audit_v1_guard.json']
v=dict(utc=datetime.now(timezone.utc).isoformat(),type='POST_RESULT_SOURCE_QUALITY_CORRECTION_NOT_PREREGISTERED_PREDICTION',original_v1_results_unchanged=True,actual_response_role='CLIENT_CHALLENGE_NOT_ARTICLE_METADATA',anchors=anchors,retained_transfer_complete=True,old_mechanical_P1=old['P1'],corrected_P0='PARTIAL_PROTOCOL_CHALLENGE_STOP_GATE_FALSE_NEGATIVE',corrected_P1='NOT_READY_CLIENT_CHALLENGE',corrected_P2='NOT_READY',deviation='Finite title detector omitted Client Challenge wording; four inert metadata/link tags were parsed despite challenge stop requirement. Identity false, zero pointers, no scripts/assets/links executed or further requests.',frozen_logic_reproduction_is_not_full_protocol_certification=True,source_GETs_total=1,additional_GETs=0,bindings={p:sha(p) for p in paths})
with (R/'results/E779/v1/challenge_correction_freeze_v2.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print('E779 actual-source challenge false negative frozen additively; correctedP0partial/P1P2NOT_READY, originalresults unchanged')
