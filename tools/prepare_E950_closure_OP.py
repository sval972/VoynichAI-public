from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,now
url='https://users.iit.demokritos.gr/~bgat/ICDAR2015_gatos.pdf'
write('data/metadata/E950_closure_plan.json',dict(utc=now(),report_path='reports/E950_GRPOLY_PRIMARY_LOCATOR_REPORT.md',report_draft='reports/E950_GRPOLY_LOCATOR_REPORT_draft.md',expected_projection_metadata=dict(representation='STRING',full_representation_scalars=14606,serialized_return_bytes=15127,window_scalars=8000,unread_remainder_scalars=6606,window_UTF8_SHA256='dba38e44dc2c382427c5fa738c10b7de6963d74208981979165a8e909b218b4f',selected_URL=url,prediction_pass=True,tool_raised=False),guard_tags=['OP_E950_registration_v1','OP_E950_build_v1','OP_E950_qualification_build_v1','OP_E950_qualification_v1','OP_E950_freezer_preparation_v1','OP_E950_freeze_v1','OP_E950_launch_gate_v1','OP_E950_authorize_call_v1','OP_E950_final_v1','OP_E950_reading_prepare_v1','OP_E950_reading_return_v1'],scope_description='One named GRPOLY-DB institutional locator query, first pointer only; source/ink/TRAIN not admitted',qualified_discovery_facts=dict(first_selected_URL=url,four_literal_candidates=True,selected_and_unselected_PDFs_NOT_OPENED=True,paper_title_author_snippets_not_authenticated=True,unselected_copy_claims_line_word_character_annotations_not_ink_contract=True,published_evaluation_summaries_exposed_not_our_evaluation_or_calibration=True,title_OCR_spacing_variation_preserved=True,no_source_TRAIN_or_ink_annotation_contract_established=True,public_native_material_identified=False),closed_scopes=250,previous_latest_id='E949',latest_state_text='''## Latest E950 — first institutional GRPOLY-DB paper pointer only

P0PASS/CANDIDATE_LITERAL_URL_ONLY/True. ONE namedquery STRING14606/window8000/
tail6606CLOSED/4literal4uniqueURLs; firstselected
https://users.iit.demokritos.gr/~bgat/ICDAR2015_gatos.pdf. PDFunopened; title/
authors searchclaims/spacingvariants preserved. Laterunselectedcopy describes
line-word-characterannotations, not verifiedink/TRAINcontract; publishedeval
summariesexposed/notourcalibration. Report reports/E950_GRPOLY_PRIMARY_LOCATOR_REPORT.md.
2actualworkers0-ended/oneoriginalprojectionCOMPLETE/fullflow-partialsqualified.''',next_state_text='''## Immediate next — no new experiment registered

ExactselectedE950URL history/manualpriorreview before any registered PDFidentity/
annotation-role scope. Pointer not authentication; region/transcriptionlabels not
inktruth. Priorclosedoverlap wouldblocknewread, no latercopyreplacement. E949
negative/E945TEST/E946-E947closedroutes/holdouts unchanged. PhysicalNOT_READY.''',closure_note='E950 CLOSED P0PASS/CANDIDATE_LITERAL_URL_ONLY/True; GRPOLYquery14606/window8000/tail6606CLOSED/4URI-firstbgatICDAR2015paperPDFselectedunopened/title-authorsnotauthenticated/line-word-characterlabelsnotink-TRAINcontract/no dataadmission/250closed17oldpartials/2actualworkers0-ended.'))
print('E950 pointer-only closure interpretation recorded; no PDF or new source read.')
