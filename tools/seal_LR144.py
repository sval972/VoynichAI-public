from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
from tools.LR144_reference import text,anchor
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
a=read('results/LR144/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_ARUNDEL_CATALOGUE_RECORDS' and a['checked_bindings']==132 and a['managed_calls']==1 and a['record_opens']==0 and a['candidate_headers']==12 and a['gates']==dict(P1='NOT_READY',P2='NOT_READY')
for p,h in a['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
g=read('logs/storage_resume_2026_10_03/OP_LR144_final_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
source,_=text(read('literature/notes/LR144/00_search_return.json')['tool_result']);selection=read('literature/notes/LR144/candidate_decisions.json');first=selection['candidates'][0];assert not first['decision']['eligible'] and first['url']=='https://searcharchives.bl.uk/catalog/040-002039448'
spans=[]
for role,literal in [('HEADER','Arundel MS 165 - British Library'),('REPORTED_ITEM','De arte, quæ dicitur notaria, libellus.'),('REPORTED_START','fol. 100. b.'),('REPORTED_INCIPIT','Preciosa anima philosophorum'),('UNRESOLVED_IDENTIFIER','ark:/81055/vdc_100000000395.0x0002b5')]:
    start=source.index(literal);assert first['start']<=start<first['end'];spans.append(dict(role=role,**anchor(source,literal,start)))
obs=dict(source='literature/notes/LR144/00_search_return.json',after_final_audit=True,does_not_repair_selector_or_final_gate=True,search_claims_not_opened_record_or_manuscript=True,reported_Arundel_start='100.b',endfolio='UNKNOWN',witness_dependency='REPORTED_DEPENDENT_ON_OXFORD',literal_record_lead=first['url'],anchors=spans,single_observer=True)
with (R/'results/LR144/v1/incidental_search_observations.json').open('x',encoding='utf8') as f:json.dump(obs,f,indent=2,ensure_ascii=True);f.write('\n')
exposure=dict(managed_calls=1,queries=2,combined_candidate_headers=12,record_opens=0,ordinary_GETs=0,PDF_or_image_or_original_manuscript_views=0,source_role='Search metadata DEVELOPMENT only; selector false-negative preserved',incidental_unrelated_catalogue_descriptions_retained=True,after_audit_search_claim_annotations=True,no_per_query_count_inference=True,no_native_or_protected_body=True,no_pointer_follow=True,all_owned_stages_ended=True,P0=a['P0'],gates=a['gates'],full_encoder='NOT_READY',key_language_translation=False)
with (R/'data/metadata/LR144_exposure_log.json').open('x',encoding='utf8') as f:json.dump(exposure,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read('data/metadata/LR144_'+name+'.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR144').glob('*') if p.is_file()]
for tag in ['OP_LR144_evidence_freeze_v1','OP_LR144_final_audit_v1']:
    for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/'+tag+suffix)
note='LR144 CLOSED:one combined managedcall/twoqueries/12headers, zero eligible/opens; P1P2NOT_READY. ExactArundel165catalogue header returned but frozen context misses Latin periphrasis, selector false-negative preserved/no repair. Search-only item5/start100.b/incipit metadata remains unverified; blank digitisedfield/genericadvice notabsenceproof, no endfolio inferred.89sourcefree checks/fouractualprepare-finaldrivers/132bindingauditPASS/guardsclean, zero PDF/image/original/native/protectedaccess. Next separatelyregister direct literalrecord metadata identity/delivery check; Arundel reported dependentOxford, not independentcorroboration.'
print(seal('LR144','reports/LR144_ARUNDEL_WITNESS_CATALOGUE_REPORT.md',note,paths,'Frozen lexical selector false-negative with literal primary record lead; no original witness or operative rules read',b))
