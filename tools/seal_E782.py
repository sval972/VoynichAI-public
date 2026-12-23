from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E782/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_RECORD_AND_FROZEN_GATES' and a['actual_network_starts']==2 and a['entity_bytes']==5045 and not a['selected']
g=read('logs/storage_resume_2026_10_03/E782_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E782_{name}.json')['bindings'])
v=dict(ordinary_GETs=2,catalogue_queries=2,item_metadata_GETs=0,PDF_downloads=0,image_views=0,historical_article_body=False,native_or_protected_body=False,source_role='Development catalogue only',separate_queries_preserved=True,actual_integer_years_rejected_by_frozen_string_only_rule=True)
with (R/'data/metadata/E782_exposure_log.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E782').rglob('*') if p.is_file()]
note='E782 CLOSED:2fixedcatalogueGETs, date1874numFound0/titleHermesPhilologienumFound20/5045completebytes. P1JSONPASS/date-leadpredictionfailed/P2NOT_READY, no explicit1874date; frozenstring-onlyrulerejectsactualintegeryears, unchanged.12date/4selectioncontrols+reusedgatesPASS;19bindingindependentaudit/clean guards.0item/PDF/image/native/protectedbody. Volume8/yearmismatchnextasexplicitnewhypothesis, nothistoricalcorrection.'
print(seal('E782','reports/E782_HERMES_DATE_TITLE_COMPARISON_REPORT.md',note,paths,'Two bounded catalogue queries, no target admitted; type/domain limitations explicit',b))
