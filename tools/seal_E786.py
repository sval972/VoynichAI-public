from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E786/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_READING_RECORD' and a['P0']=='PASS_SCOPED_EXECUTION_RECORD' and a['checked_bindings']==107 and len(a['views'])==25 and a['operational_encoder_status']=='NOT_READY' and a['pagination_status']=='PARTIAL_OR_CONFLICTING'
g=read('logs/storage_resume_2026_10_03/E786_final_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E786_{name}.json')['bindings'])
b.update(read('results/E786/v1/observation_freeze.json')['bindings'])
v=dict(rendered_PDF_pages=list(range(317,342)),viewed_PDF_pages=list(range(317,342)),views=25,repeats=0,new_distinct_visual_pages=25,article_candidate_pages=list(range(317,341)),boundary_page=341,actual_direct_printed_labels=list(range(304,327)),unlabelled_opening_pages=[317,341],inferred_not_direct_printed_labels={'317':'303','341':'327'},full_diplomatic_transcription=False,source_role='Unblinded Toronto derivative historical DEVELOPMENT',previous_E785_full_embedded_layer_exposure=True,new_text_extractions=0,new_OCR=0,network_requests=0,native_or_protected_body=False,combined_E784_E786_distinct_visual_pages=35,complete_encoder='NOT_READY',single_observer=True,external_peer_review=False)
with (R/'data/metadata/E786_exposure_log.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/E786').glob('*.json')]
paths+=['tools/update_state_after_E785.py','tools/update_state_after_E785_v2.py','logs/E785_state_milestone_update_v2.json','logs/project_state_archives/PROJECT_STATE_pre_E785_milestone_update.md','logs/storage_resume_2026_10_03/OP_E785_state_update_v1.log','logs/storage_resume_2026_10_03/OP_E785_state_update_v1_guard.json','logs/storage_resume_2026_10_03/OP_E785_state_update_v2.log','logs/storage_resume_2026_10_03/OP_E785_state_update_v2_guard.json']
note='E786 CLOSED:fixedPDF317–341once/216dpi/25views;directlabels304–326,unlabelledopenings303/327inferred only. Rosearticleends326/nextToledotitle. Olderaccount:jointlexical/auxiliaryposition,8places+crossing,shapevariants/physicalleadruling;newartrole-switchclaimsseparate. FullencoderNOT_READY:basefigures/lexiconmissing,verbpassageomittedinprint,nounscopeinsufficient. R/O/a/Florentinevariants/normalization/attributiondisputepreserved.13geometry/typedwindow/path/3syntheticAPIchecks;107bindingindependentrecordauditPASS/guards clean.0newtext/network/native/protectedbody. NextfullerMentz1912edition/witnessroute, noinventedkey/nativeimagerescue.'
print(seal('E786','reports/E786_ROSE_FIXED_ARTICLE_READING_REPORT.md',note,paths,'Fixed historical article reading; scoped record pass, partial labels and incomplete operational specification',b))
