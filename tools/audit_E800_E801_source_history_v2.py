"""Post-result correction: prior source/exposure evidence, not retroactive qualification."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,v):
    with (R/p).open('x',encoding='utf8') as f:json.dump(v,f,indent=2,ensure_ascii=True);f.write('\n')
def ledger(prior,new):
    old=set().union(*(set(x) for x in prior));fresh=set(new)-old
    return dict(prior_distinct=sorted(old),new_distinct=sorted(fresh),repeat_pages=sorted(set(new)&old),cumulative_distinct=sorted(old|set(new)),total_events=sum(map(len,prior))+len(new))
controls=[]
for prior,new,distinct,repeats,total in [([[1,2],[3,4]],[1,2,3],[],[1,2,3],7),([[1]],[2],[2],[],2),([[],[]],[],[],[],0),([[1,1]],[1],[],[1],3)]:
    x=ledger(prior,new);assert x['new_distinct']==distinct and x['repeat_pages']==repeats and x['total_events']==total;controls.append(dict(prior=prior,new=new,expected=x))
old='data/raw/external_methods/E755/source_entity.bin';new='data/raw/external_methods/E800/00_entity.bin';digest=sha(old);assert digest==sha(new)=='dc10689a0cd8d2114b080ed16042d00c745a5eb4a7410fe24d6a98597ebcc4d7' and (R/old).read_bytes()==(R/new).read_bytes()
r755=read('data/metadata/E755_preregistration.json');r800=read('data/metadata/E800_preregistration.json');assert r755['exact_url']==r800['url']=='https://www.mgh-bibliothek.de/dokumente/a/a147733.pdf'
e755=read('data/metadata/E755_exposure_log.json');e756=read('data/metadata/E756_exposure_log.json');a755=read('results/E755/v1/independent_audit.json');a756=read('results/E756/v1/independent_audit.json');a800=read('results/E800/v1/independent_audit.json');a801=read('results/E801/v1/independent_audit.json')
assert a755['scope_closed'] and a756['scope_closed'] and a755['utc']<r800['utc'] and a756['utc']<read('data/metadata/E801_preregistration.json')['utc']
assert e755['PDF_pages_viewed_once']==[1,2] and e756['PDF_pages_viewed_once']==list(range(3,12)) and a801['pages_viewed']==list(range(1,9))
counts=ledger([e755['PDF_pages_viewed_once'],e756['PDF_pages_viewed_once']],a801['pages_viewed']);assert counts['new_distinct']==[] and counts['cumulative_distinct']==list(range(1,12)) and counts['total_events']==19
bindings={}
for scope in ['E755','E756','E800']:
    manifest=read('results/'+scope+'/report_artifact_manifest.json');assert manifest['status']=='pass'
    for p,h in manifest['hashes'].items():assert sha(p)==h,(scope,p);bindings[p]=h
for p,h in a801['bindings'].items():assert sha(p)==h,p;bindings[p]=h
paths=[old,new,'data/metadata/E755_preregistration.json','data/metadata/E756_preregistration.json','data/metadata/E755_exposure_log.json','data/metadata/E756_exposure_log.json','reports/E755_MGH_SCAN_IDENTITY_REPORT.md','reports/E756_JOHNEN_HISTORICAL_RULE_READING_REPORT.md','reports/E800_LITERAL_MGH_PDF_ADMISSION_REPORT_v2.md','tools/audit_E800_E801_source_history_v2.py','results/E755/v1/independent_audit.json','results/E756/v1/independent_audit.json','results/E800/v1/independent_audit.json','results/E801/v1/independent_audit.json']
for p in paths:bindings[p]=sha(p)
proof=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_ADDITIVE_SOURCE_HISTORY_RECONCILIATION',post_result=True,source_history_premise_not_retroactively_qualified=True,exact_URL_equal=True,raw_bytes_equal=True,sha256=digest,bytes=(R/old).stat().st_size,program_acquisitions=['E755','E800'],prior_identity_scope='E755',prior_operational_reading_scope='E756',prior_view_ranges=[e755['PDF_pages_viewed_once'],e756['PDF_pages_viewed_once']],E801_repeated_view_pages=a801['pages_viewed'],E801_new_distinct_pages=0,cumulative_views=counts,unviewed_by_four_scopes=list(range(12,42)),controls=controls,bindings=bindings,checked_bindings=len(bindings),no_new_request_or_render_or_view=True,no_native_or_protected_body=True,old_original_audits_and_manifests_preserved=True)
proofpath='results/E801/v1/source_history_reconciliation_v2.json';write(proofpath,proof)
for scope,original in [('E800',a800),('E801',a801)]:
    corrected=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_ADDITIVE_SOURCE_HISTORY_CORRECTION',P0='PARTIAL_PRIOR_SOURCE_HISTORY_MISCLASSIFIED',original_P0=original['P0'],original_audit_path='results/'+scope+'/v1/independent_audit.json',original_audit_sha256=sha('results/'+scope+'/v1/independent_audit.json'),reconciliation_path=proofpath,reconciliation_sha256=sha(proofpath),prior_identity_already_E755=True,prior_rule_reading_already_E756=True,no_new_source_identity_or_independent_corroboration=True,original_scoped_software_checks_not_full_history_verification=True,correction_after_result_not_old_gate_repair=True,bytes_and_software_results_preserved=True)
    write('results/'+scope+'/v1/source_history_correction_v2.json',corrected)
write('data/metadata/E800_exposure_log_v2.json',dict(original_log_path='data/metadata/E800_exposure_log.json',original_log_sha256=sha('data/metadata/E800_exposure_log.json'),P0='PARTIAL_PRIOR_SOURCE_HISTORY_MISCLASSIFIED',repeated_exact_URL_GET=True,source_already_identified_and_retained_by_E755=True,program_acquisition_count=2,second_entity_bytes=3956716,source_sha256=digest,E800_source_page_views=0,work_identity_at_project_level='KNOWN_PRIOR_E755_JOHNEN1917',no_native_or_protected_body=True,original_log_preserved=True))
write('data/metadata/E801_exposure_log_v2.json',dict(P0='PARTIAL_PRIOR_SOURCE_HISTORY_MISCLASSIFIED',source_sha256=digest,PDF_pages_viewed_once_within_E801=list(range(1,9)),cross_experiment_repeated_pages=list(range(1,9)),new_distinct_pages=0,prior_E755_pages=[1,2],prior_E756_pages=list(range(3,12)),cumulative_distinct_pages=list(range(1,12)),cumulative_page_view_events=19,old_DPI=144,new_DPI=216,unviewed_by_four_scopes=list(range(12,42)),eight_views_complete_in_order=True,no_new_network_or_OCR_or_text=True,no_native_or_protected_body=True,no_independence_or_fresh_validation_claim=True))
print(json.dumps(dict(status=proof['status'],bytes_identical=True,new_distinct_pages=0,cumulative_distinct_pages=11,cumulative_view_events=19,checked_bindings=len(bindings),corrected_P0='PARTIAL_PRIOR_SOURCE_HISTORY_MISCLASSIFIED')))
