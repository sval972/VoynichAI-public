from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E783/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_RECORD_AND_FROZEN_GATES' and a['actual_network_starts']==3 and a['entity_bytes']==97642 and a['selected']==['hermeswies08wies']
g=read('logs/storage_resume_2026_10_03/E783_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E783_{name}.json')['bindings'])
v=dict(ordinary_GETs=3,catalogue_queries=2,item_metadata_GETs=1,PDF_downloads=0,image_views=0,historical_article_body=False,native_or_protected_body=False,source_role='Development catalogue and separate item metadata',identifier='hermeswies08wies',container_date_conflict='1886 metadata vs LR133 target1874; unresolved',container_gate='LEAD_OR_UNKNOWN',literal_PDF_lead='hermeswies08wies.pdf',PDF_degradation_warning_preserved='invalid-jp2-headers')
with (R/'data/metadata/E783_exposure_log.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E783').rglob('*') if p.is_file()]
note='E783 CLOSED:volume8query1hit/date1873query0, firstliteralhermeswies08wiesmetadata admitted/97642totalbytes. Date1886conflictswithtarget1874, P2LEAD_OR_UNKNOWN; literalPDF24,674,631bytes/md5/sha1 and invalid-jp2-headerswarning retained, noPDFyet.16target/4selectioncontrols+reusedgatesPASS;19bindingindependentaudit/guards clean.0PDF/image/native/protectedbody. Nextregisterscanadmission/fixedidentityreading, noyearcorrection.'
print(seal('E783','reports/E783_HERMES_VOLUME_NEIGHBOR_YEAR_REPORT.md',note,paths,'One separate journal-volume lead with unresolved catalogue date and unread derivative PDF',b))
