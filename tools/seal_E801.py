from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
a=read('results/E801/v1/independent_audit.json');c=read('results/E801/v1/source_history_correction_v2.json');proof=read(c['reconciliation_path']);assert a['checked_bindings']==510 and a['pages_viewed']==list(range(1,9)) and a['P1']=='PRINTED_IDENTITY_SUPPORTED' and a['P2']=='FIXED_WINDOW_READING_ONLY'
assert c['P0']=='PARTIAL_PRIOR_SOURCE_HISTORY_MISCLASSIFIED' and proof['E801_new_distinct_pages']==0 and proof['cumulative_views']['total_events']==19 and sha(c['reconciliation_path'])==c['reconciliation_sha256']
for p,h in a['bindings'].items():assert sha(p)==h,p
for p,h in proof['bindings'].items():assert sha(p)==h,p
for i in range(1,9):
    g=read(f'logs/storage_resume_2026_10_03/E801_view_{i:02}_prepare_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for tag in ['OP_E801_final_audit_v1','OP_E800_E801_source_history_v2']:
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert read('results/E801/v1/final_supervisor.json')['child_ended']
b={}
for name in ['preregistration','code_freeze']:b.update(read('data/metadata/E801_'+name+'.json')['bindings'])
paths=['data/metadata/E801_exposure_log_v2.json','reports/E800_LITERAL_MGH_PDF_ADMISSION_REPORT_v2.md','results/E800/source_history_correction_manifest_v2.json']
for tag in ['OP_E801_geometry_audit_v1','OP_E801_pre_view_v1','OP_E801_final_audit_v1','OP_E800_E801_source_history_v2','OP_E800_source_history_seal_v2']:
    for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/'+tag+suffix)
note='E801 CLOSED WITH SOURCE-HISTORY CORRECTION:8fullPDFviews1-8once216dpi withinrun, butALL repeatpriorE755/E756sourcepages/newdistinct0/cumulative11distinct19events. ExactsourcealreadyidentifiedJohnen1917inE755;E800duplicateGET. CorrectedP0PARTIAL_PRIOR_SOURCE_HISTORY_MISCLASSIFIED, original510bindinglocalauditPASS preserved/P1printedidentity/P2fixedwindow/P3notreadyforimplementation. 30controls/sevenstageddrivers/fouractualprocesscases, render13.27613sec/14076845PNGbytes, terminalindependentgeometry+PNGchecks beforeviews, guardsclean/allchildrenended. Frozenoldhistory/sourcepremisesfalse; postresultcorrectionnotrepair/independentcorroboration. No newnative/protectedbody/encoder; close duplicatebranch/sourcehistorygate next.'
print(seal('E801','reports/E801_MGH_FIXED_ORIENTATION_READING_REPORT.md',note,paths,'Repeated documentary reading with explicit source-history protocol partial; no new distinct source pages',b))
