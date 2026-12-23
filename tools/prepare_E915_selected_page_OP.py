from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_130.json')['closed_scopes']==214
a=read('results/E914/v1/independent_audit.json');assert a['P1']=='CANDIDATE_LITERAL_URL_ONLY'and a['prediction_pass']is True
p=a['projection'];url=p['selected_URL'];assert url==p['unique_candidate_URLs'][0]=='https://www.unifr.ch/inf/diva/en/research/software-data/diva-hisdb.html'
history='data/metadata/E915_selected_page_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[]),history)
hits=[]
for f in (R/'reports').glob('*.md'):
 if url in f.read_text(encoding='utf8'):hits.append(f.relative_to(R).as_posix())
write('data/metadata/E915_selected_page_preparation.json',dict(utc=now(),registered=False,executed=False,URL=url,
 source_selected_first_not_unselected_paper=True,source_final='results/E914/v1/independent_audit.json',
 source_final_SHA256=sha('results/E914/v1/independent_audit.json'),source_seal='results/E914/report_artifact_manifest.json',
 source_seal_SHA256=sha('results/E914/report_artifact_manifest.json'),source_wrapper='results/E914/v1/raw/0.json',
 source_wrapper_SHA256=sha('results/E914/v1/raw/0.json'),source_window_SHA256=p['window_UTF8_SHA256'],
 history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_exact_URL_report_candidates=hits,
 prior_exposure='E914onequery7142scalarsearchwindow COMPLETE; providerdescription and unselectedpaperexcerpt exposed, no selectedpage/PDF/assetbody opened.',
 manual_review='E914selectedliteral firstorder preserved; E913oldroute unavailable/closed/no cause inference; E912featurelimit/H012untested/sourcecomparability and ink-role support missing.',
 no_firstuse_pristine_independence_claim_from_bounded_index_or_manual_misses=True,
 proposed_named_target_anchor='DIVA-HisDB Website',proposed_context_heading='Download',
 source_informed_new_question_not_E913_general_release_keyword_gate=True,
 old_closed_URL='https://diuf.unifr.ch/main/hisdoc/diva-hisdb',
 any_closed_or_insecure_target_ineligible_no_upgrade_followup=True,
 no_new_request_parse_page_PDF_image_label_native_model_or_holdout=True))
brief='''# E915 design brief — selected institutional page and named website anchor

20October2026 America/Chicago. DRAFT / NOT REGISTERED / NOT EXECUTED.

ExactfirstselectedE914literal:
https://www.unifr.ch/inf/diva/en/research/software-data/diva-hisdb.html
E914searchwindow identifies a Download heading followed by DIVA-HisDB Website,
but not that anchor's literaldestination. This is source-informed planning,
not independentfreshdiscovery/currentpageverification. Unselectedpaper stays
unselected/unopened. Whole7142scalarsearchwindow/documentaryclaims alreadyexposed.

Propose one exactmetadataHTMLGET/newhost+literalURL, no redirects/retries/search/
assets. Before request register/qualify/freeze/commit/permit, cap/deadlines/
strictencoding/sourcehashes/independentmetadata+hrefchecks. Freeze a precise
newquestion: does this page identify the dataset and give a qualified static
HTTPSliteral behind the named DIVA-HisDB Website anchor in Download context?
Retain rawanchor/spelling/href/headingcontext and sourceorder, ambiguity/duplicates/
rejectedlinkscaps/uncertainty. IncludeH4context if declaredbefore source; search
extract's headingdepth is a lead, not a provenHTMLstructure. Any generic
annotationclaim remains source-stated metadata, not usablepixelmask/lettertruth.

This is a distinct named-anchor question, not E913's oldgeneralrelease-keyword
predicate or a repair of its unavailableattempt/None. Old exactroute/trailing-
slashalias and insecure/protected/signedtargets must remainineligible; no HTTP
upgrade, guessedalias, laterprettierlink/substitutedpaper or automaticfollowup.
If missing/uncertain/ineligible, preserve negative/unknown and stopthisscope.
Any laterasset/repository/readscope needs literalURL+knownSHA/proposedpages
history and roles/newprotocol BEFORErequest. No signup/contact/JS/browserrun.

HistoryliteralURL/noPDFpages plus manualE914/E913/E912review prepared; index/
manualmisses not firstuse/pristine/copy/modelindependence. ActualHTMLbytes not
acquired; searchreturnselfdescription not authenticatedprovider/release/version/
license/period/accessibility. Pixelink versuslayoutregion versusline/textlabels,
uncertainty and releasepartitions require separategrounding beforefeaturework.
No publicly availabletestlabels/nativeVAL-FINALbody exposure bydefault.

Plain-language report/question/approach/findings/limits/next, state/log/seal/
localcommits. Raw/checksums/witnesses/uncertainty/frozennegative results/16old
partials/E901nonpass/oldabsences/splits/exposure/exclusions/holdouts/LFS/map
preserved. Allprojectlocal. H012untested/no script/key/language/meaning claim.
No push/publish/contact/cloud/reset/model/native values. GoalACTIVEtoward~1%
authorizedreplenishedremaining/latest78%, finish/checkpointreserve.
'''
with local('experiments/E915_design_brief.md').open('xb')as out:out.write(brief.encode('utf8'))
print('E915selectedpage/namedanchor draft and history prepared; no request or sourcebodyparse.')
