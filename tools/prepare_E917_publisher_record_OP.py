from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_132.json')['closed_scopes']==216
a=read('results/E916/v1/independent_audit.json');assert a['P1']=='METHODS_PAPER_LITERAL_POINTER_ONLY'and a['prediction_pass']is True
url=a['analysis']['selected_named_pointer']['resolved_URL'];assert url=='https://ieeexplore.ieee.org/abstract/document/8270154'
history='data/metadata/E917_publisher_record_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[]),history)
hits=[]
for base in ['reports','literature/notes']:
 for p in (R/base).glob('*.md'):
  text=p.read_text(encoding='utf8')
  if url in text or '8270154'in text:hits.append(p.relative_to(R).as_posix())
write('data/metadata/E917_publisher_record_preparation.json',dict(utc=now(),registered=False,executed=False,URL=url,
 source_final='results/E916/v1/independent_audit.json',source_final_SHA256=sha('results/E916/v1/independent_audit.json'),
 source_seal='results/E916/report_artifact_manifest.json',source_seal_SHA256=sha('results/E916/report_artifact_manifest.json'),
 source_metadata_witnesses=read('data/metadata/E916_preregistration.json')['sources'],
 history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_exact_URL_or_ID_report_candidates=hits,
 manual_review='E916localnamedpointeronly; IEEErecord notopened/title-author-year-DOI-paperidentity unknown. E915websitepossiblealias NOTFOLLOWED; E914unselected2016paper notsubstituted; H012/GTroles unresolved.',
 unreviewed_other_candidate_reports_require_read_before_registration=[p for p in hits if p!='reports/E916_LOCAL_METHODS_POINTER_REPORT.md'],
 proposed_question='Does the exact linked publisher record explicitly establish bibliographic identity/version/DOI and documentary routes for later methods reading?',
 proposed_tool='One exact managed web.open, metadata-only bounded original window/capture frozen before call; no directGET/client fallback/search/click/assets by default.',
 no_title_author_year_DOI_inferred_from_opaque_document_ID=True,
 source_pointer_label_not_verified_paper_identity_or_GT_semantics=True,
 bounded_index_manual_misses_not_firstuse_pristine_independence=True,
 no_network_publisher_page_paper_PDF_image_label_native_or_model_access=True))
brief='''# E917 design brief — exact linked publisher record, bibliographic metadata

20October2026 America/Chicago. DRAFT / NOT REGISTERED / NOT EXECUTED.

ExactE916namedmethods-pointer literal:
https://ieeexplore.ieee.org/abstract/document/8270154
Sourceprovidersaid ICDAR2017 Competition Paper, but record/title/authors/year/
DOI/version/body/accessibility notverified. DocumentID opaque; do notinfer
title/versionfromnumber or assume sourceanchor correctlyidentifies paper.

Propose ONE managedweb.open of exactliteral to inspect boundedbibliographic
metadata: whattitle/version/DOI and documentaryroutes are explicitlygiven?
Registerexacttoolarguments/wrapper-retention/representation/window/identity-
uncertainty/prediction/independentchecks/reading/caps BEFOREcall. No sourceGET/
clientsubstitution/search/click/alternateversion/paper/PDF/image/asset followup
bydefault. Ifunavailable, stop/preserveunknown/no workabsence or causediagnosis.
ToolwrappernotHTTPwireentity/independentwitness; remoteinternalrequests and
backendnotcontrolled/fingerprinted. Logallincidentalmetadata/exposure, no
pristinefutureevaluationclaim. A sourceabstract is not fullmethods evidence.

LiteralURL/noPDFpageshistory and exactURL/documentID reportscan prepared;
read anynewcompletedcandidateentries before registration. Index/manualmisses
notfirstuse/pristine/copyindependence. E916separatemetadatawitnesses sameHTML,
newrecordnotautomaticallyindependentdataset/writingevidence. H012untested;
GTink/layoutregion/line/transcription meanings andsplitroles stillunresolved.
Methods/body acquisition/pages need exactURL/knownSHA/pages/history/protocol
later; no automaticall-linkopening/download/publictestlabels/nativeVAL-FINAL.

E915website.html possiblealias remainsNOTFOLLOWED/notclosed-scopeclearance/
E913failurecause. E914unselected2016paper notsubstituted. This is a newmethods
bibliographydependency, not recoveryofclosedsourcebudgets or annotationtruth.
Ifmetadata contradictsanchorlabel, retainbothclaims andflagit.

Plain-language reports/state/log/seal/localcommits; all artifacts/TEMP/cache/
envinsideproject. Raw/checksums/witnesses/uncertainty/frozennegatives/16old
partials/E901nonpass/oldabsences/splits/exposure/exclusions/holdouts/LFS/map
preserved. No push/publish/contact/cloud/reset/native/model values. GoalACTIVE
toward~1%authorizedreplenishedremaining/latest76%, finish/checkpointreserve.
'''
with local('experiments/E917_design_brief.md').open('xb')as out:out.write(brief.encode('utf8'))
print('E917exactpublisher-record draft/history only; no record or paper accessed.')
