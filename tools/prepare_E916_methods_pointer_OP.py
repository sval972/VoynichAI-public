from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_131.json')['closed_scopes']==215
a=read('results/E915/v1/independent_audit.json');assert a['P1']=='NAMED_WEBSITE_POINTER_ONLY'and a['prediction_pass']is True
source='results/E915/v1/run/producer.json';raw='data/raw/annotation_metadata/E915/entity.bin'
assert a['bindings'][source]==sha(source)and a['bindings'][raw]==sha(raw)
provider=read('data/metadata/E915_preregistration.json')['URL'];published=a['metadata']['selected_named_pointer']['resolved_URL']
assert published=='https://diuf.unifr.ch/main/hisdoc/diva-hisdb.html'
h1='data/metadata/E916_provider_version_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=provider,sha256=sha(raw),PDF_pages=[]),h1)
h2='data/metadata/E916_published_possible_alias_history.json';p=drive('data/metadata/OP006_source_history_index.json',dict(url=published,sha256=None,PDF_pages=[]),h2)
write('data/metadata/E916_methods_pointer_preparation.json',dict(utc=now(),registered=False,executed=False,
 local_metadata_source=source,local_metadata_source_SHA256=sha(source),source_raw_HTML=raw,source_raw_HTML_SHA256=sha(raw),
 source_final='results/E915/v1/independent_audit.json',source_final_SHA256=sha('results/E915/v1/independent_audit.json'),
 source_seal='results/E915/report_artifact_manifest.json',source_seal_SHA256=sha('results/E915/report_artifact_manifest.json'),
 provider_URL=provider,history_path=h1,history_SHA256=sha(h1),history_status=h['status'],
 known_published_pointer=published,possible_alias_history=h2,possible_alias_history_SHA256=sha(h2),possible_alias_history_status=p['status'],
 published_pointer_same_declared_work_site_as_E913_not_independent=True,html_suffix_not_old_failure_cause_or_alias_clearance=True,
 published_pointer_NOT_FOLLOWED=True,no_retrieval_authorized_by_this_preparation=True,
 proposed_named_anchor='ICDAR2017 Competition Paper',proposed_context_heading='More information',
 proposed_scientific_dependency='Determine what annotation labels mean before ink/region/line features can be qualified.',
 planning_premise='E914registeredsearchwindow already exposed the specifically named competition-paper link text; its retainedHTMLhref remains unselected/unread by human.',
 local_scope_no_raw_HTML_reparse_newGET_PDF_page_asset_or_label=True,
 no_local_target_anchor_or_href_selected_before_registration=True,
 manual_review='E915providerpointeronly/possiblealias; E914firstselectedURL and unselected2016paper; E913closedunavailableinput; E912uncertaininkfeature; H012untested.',
 no_firstuse_pristine_copy_independence_from_bounded_index_or_manual_review=True,
 new_annotation_semantics_dependency_not_substitution_or_rescue_of_selected_website_result=True))
brief='''# E916 design brief — local specifically named methods-paper pointer

20October2026 America/Chicago. DRAFT / NOT REGISTERED / NOT EXECUTED.

Scientific dependency: distinguish annotation of ink, layoutregions, lines or
transcription before applying a joining measurement. Providerintendedtasks
alone do not establish labelsemantics. E915's publishedwebsitepointer passes a
literalmetadata gate but may be a same-work/sitealiasofE913; it is NOTFOLLOWED,
notnewindependentdata/oldfailurecause/canonicalroute orclosed-scopeclearance.

Proposed newlocalquestion uses exactretainedE915producer metadata JSON, hashbound
to its rawHTML/final/seal. E914alreadyreadsearchwindow advertises the exact
label ICDAR2017 Competition Paper under More information. Freeze a targeted
firstnamed-link/source-order/context/staticURL/ambiguity predicate BEFORE
selecting that label's href from the localledger. No rawHTMLreparse/newGET/
paper/PDFpage/image/dataset/annotationlabel/model/nativebody. If absent or
ineligible, preserve negative and do not substitute E914's unselected2016paper
or anotherlabel. This newannotation-semantics dependency does not replace or
rescue E915's selectedwebsite result. Its paperhrefis currentlyunknown.

HistoryknownproviderURL+rawHTMLSHA/noPDFpages and publishedpossible-aliasURL
screening prepared; boundedindex/manualmisses notfirstuse/pristine/independence.
ManualE915/E914/E913/E912review preserved. No automaticpermissiontofollowthe
.htmlpointer or readclosedroute viaalias. CurrentHTML alreadymachineprocessed/
sourceaware; newlocator wouldremain documentarydiscovery, not independenttest.

Register/qualify/freeze/localrelease/permit before semanticlocaltargetselection.
Keepfirstcandidatebeforeeligibility, raw/derivedhrefs/sourcecontext/allrejections/
duplicates/uncertainty and originalsourceversions. Laterpaperacquisition ormethod
reading needs literalURL/history/knownSHA/pages/protocol first, with intended
labelroles/splits/exposure knownbefore any dataset/testvalues. No automatic
followup or all-link scan until a positive appears. Pointer is not paperidentity,
annotationtruth/rights/maskaccess or H012confirmation.

Plain-language reports/state/log/seal/localcommits. OriginalE915report/seal unchanged;
identityterminologyaddendum and checkpointbinding clarify no measuredHIGHgrade.
Allprojectlocal/raw/checksums/witnesses/uncertainty/frozennegatives/16oldpartials/
E901nonpass/oldabsences/splits/exposure/exclusions/holdouts/LFS/map preserved.
No push/publish/contact/cloud/reset/native/model values. GoalACTIVEtoward~1%
authorizedreplenishedremaining/latest77%, finish/checkpointreserve.
'''
with local('experiments/E916_design_brief.md').open('xb')as out:out.write(brief.encode('utf8'))
print('E916localmethods-pointer draft/history prepared; no semantic target selection or network.')
