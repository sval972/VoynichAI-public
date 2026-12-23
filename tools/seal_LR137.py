from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/LR137/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_METADATA_RECORDS' and a['checked_bindings']==30 and a['anchors']==6 and a['managed_calls']==2 and a['selected']==[4]
assert a['gates']['P1']=='NOT_READY_NO_NEW_ARTICLE_OR_WITNESS_RECORD' and a['gates']['lexical_candidate_false_positive']
g=read('logs/storage_resume_2026_10_03/LR137_final_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/LR137_{name}.json')['bindings'])
b.update(read('results/LR137/v1/evidence_freeze.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR137').glob('*.json')]
note='LR137 CLOSED:3fixedprimaryqueries/5returnedrecords/oneOxfordbibliographyopen. OldPersee/page47variantsexcluded; issue/authorityineligible. Bibliographywordcooccurrencefalselead, notCorpus233identity. P1/P2NOT_READY/fullencoderNOT_READY.30bindingindependentrecordauditPASS/sixanchors/guards clean;definitionsnotcertified. IncidentalsearchHaines46/47textandpartialbibliography0–431of9021explicitDEVELOPMENT;nofind/download/pixels/native/protectedbody. Allwitnesses/uncertainty/closedArchivequeryfamilypreserved.'
print(seal('LR137','reports/LR137_HAINES_WITNESS_DELIVERY_REPORT.md',note,paths,'Bounded primary metadata route failure with lexical false lead and actual incidental exposure preserved',b))
