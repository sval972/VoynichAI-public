from pathlib import Path
import sys,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_128.json')['closed_scopes']==212
a=read('results/E912/v1/independent_audit.json');assert a['prediction_pass']is True and a['H012_real_writing_untested']
url='https://diuf.unifr.ch/main/hisdoc/diva-hisdb';history='data/metadata/E913_proposed_official_route_history.json'
h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[]),history)
hits=[]
for base in ['reports','literature/notes']:
 for path in (R/base).glob('*.md'):
  text=path.read_text(encoding='utf8')
  if re.search(r'DIVA.HisDB|DIBCO|DIVA.*ground.truth',text,re.I):hits.append(path.relative_to(R).as_posix())
write('data/metadata/E913_ink_grounding_preparation.json',dict(utc=now(),registered=False,executed=False,
 proposed_URL=url,URL_status='PROPOSED_UNVERIFIED_LOCATOR_NOT_VERIFIED_OFFICIAL_CURRENT_OR_ACCESSIBLE',
 candidate_name='DIVA-HisDB',candidate_data_facts_not_established=True,
 proposed_question='Does the declared provider page document usable ink/region annotation and exact release provenance for a future joining-measurement control?',
 rationale='E912rules out monotone endpoint-mask shortcut; H012needs source-grounded ink/region/scale uncertainty before real-image use. This is a new capability question, not E911caption or old reader-grid repair.',
 history_path=history,history_SHA256=sha(history),history_status=h['status'],manual_named_report_candidates=hits,
 manual_review=['reports/E364_DIGITAL_HOLE_TOPOLOGY_QUALIFICATION_REPORT.md','reports/E360_FIRST_HISTORICAL_WORD_PHYSICAL_REPORT.md',
 'reports/E361_PARIS_SUPPLIED_KEY_FIRST_WORD_CONTROL_REPORT.md','reports/E487_HISTORICAL_WHOLE_PAGE_OBSERVATIONS_REPORT.md',
 'reports/E488_JAINA_NEXT_FACE_WRITING_READINESS_REPORT.md','reports/LR045_HISTORICAL_BENCHMARK_READINESS_REPORT.md',
 'reports/LR046_OPEN_MEDIEVAL_BENCHMARK_READINESS_REPORT.md','reports/LR047_KNOWN_LINE_PREPROCESSING_REVIEW.md',
 'reports/LR048_PRETRAINED_KNOWN_READER_READINESS_REPORT.md'],
 bounded_index_and_named_manual_misses_not_first_use_pristine_independence=True,
 old_limits='IAMregistration/accessscopeclosed; CATMuSline transcription abstractions not intrinsicunits. HistoricalE487/488late/primed/damaged/rolelimited; no Europeancomparability or native admission. E911negativeclosed/no newpagehunt.',
 origin_final='results/E912/v1/independent_audit.json',origin_final_SHA256=sha('results/E912/v1/independent_audit.json'),
 origin_seal='results/E912/report_artifact_manifest.json',origin_seal_SHA256=sha('results/E912/report_artifact_manifest.json'),
 no_new_network_sourcebody_pixel_record_body_corpus_model_or_holdout=True,
 draft_only_no_retrieval_authorized_until_registered_qualified_frozen_release=True))
brief='''# E913 design brief — named ink/region annotation source-readiness question

20October2026 America/Chicago. DRAFT / NOT REGISTERED / NOT EXECUTED.

E912 demonstrates a specific nonmonotonic joining feature: extra ink canmerge
branches and empty/full endpointmasks canmiss positive completions. H012still
untested onwriting. Before applying features to historicalsources, ink/region/
scale/uncertainty support needs grounding; a page ruling is not a script join.

Proposed named candidate DIVA-HisDB and literalroute
https://diuf.unifr.ch/main/hisdoc/diva-hisdb are UNVERIFIED leads. Do not assume
current officialstatus/accessibility/annotations/license/period/URLs from name
or memory. No datafacts established. First question is documentaryonly: does
this one providerpage identify the dataset, describe usableink/regionannotations
and give exact release/provenance locators for laterqualification?

Historylookup literalURL/noPDFpages and boundednamedmanualreport review done;
misses cannot prove firstuse/pristine/copyindependence. Read completedcandidates
before registration if any. Existing IAM/CATMuS/source-role limits preserved.
No aliasretry ofclosedIAM/Gallica/Bodleian/Curtis/Millspaughwindows orlabelrescue.

Register one exactmetadataHTMLroute and strict caps/deadlines/redirectrules/
independentidentity/projection before requesting it. No searchfallback, signup,
downloadarchive/image/label/bodyexamples/contact ornative values bydefault.
If unavailable/ineligible, preserve negative/unknown and stop the exactscope.
Any subsequent source/readscope needs newhistory/protocol and roles BEFORE
pixels/labels. Providerannotation is not independently certifiedletter truth,
Europeanperiodcomparability ormeaning. No H012confirmation bymetadata.

Plain-language reports/state/logs/localcommits. All artifacts/cache/TEMP/env
project-local; raw/checksums/witnesses/uncertainty/frozenresults/16oldpartials/
E901nonpass/splits/exposures/holdouts/LFS/map maintained. No cloud/push/publish/
contact/reset. GoalACTIVE toward~1%authorizedreplenishedremaining/latest80%.
'''
with local('experiments/E913_design_brief.md').open('xb')as f:f.write(brief.encode('utf8'))
print('E913proposed named annotation-source history/preparation only; no retrieval/pixels.')
