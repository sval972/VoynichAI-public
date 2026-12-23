from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E781/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_RECORD_AND_FROZEN_GATES' and a['actual_network_starts']==1 and not a['selected'] and a['retained_entity_bytes']==330
g=read('logs/storage_resume_2026_10_03/E781_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E781_{name}.json')['bindings'])
exposure=dict(ordinary_GETs=1,catalogue_queries=1,item_metadata_GETs=0,PDF_downloads=0,image_views=0,historical_article_body=False,native_or_protected_body=False,source_role='Development public catalogue only',source='data/raw/external_methods/E781/00_entity.bin',sha256='2bbba9cba1226be0b37470c0082069c97bc7bad7b0f62bf5c64ab75966b0ab46')
with (R/'data/metadata/E781_exposure_log.json').open('x',encoding='utf8') as f:json.dump(exposure,f,indent=2);f.write('\n')
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E781').rglob('*') if p.is_file()]
note='E781 CLOSED:1fixedHermes/year1874catalogueGET, HTTP200/330completebytes/echoedparameters, numFound0/docs0. P1JSONonlyPASS/P2NOT_READY;0item/PDF/image/native/protectedbody.36JSON/9HTTP/8unsafeID/2pathcontrolsPASS;19bindingpre-datafrozenindependentimplementationauditPASS/guardsclean. Negativequerynotarchiveabsence; nextprospective title/date comparison.'
print(seal('E781','reports/E781_HERMES_ENDPOINT_HYPOTHESIS_REPORT.md',note,paths,'Direct endpoint hypothesis worked; exact year-field query returned zero records',b))
