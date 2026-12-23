from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_129.json')['closed_scopes']==213
a=read('results/E913/v1/independent_audit.json');assert a['P1']=='NOT_READY_DECLARED_ROUTE_UNAVAILABLE'and a['prediction_pass']is None
rows=[]
for name,url in [('institutional_root','https://www.unifr.ch/'),('old_closed_route','https://diuf.unifr.ch/main/hisdoc/diva-hisdb')]:
 dest='data/metadata/E914_'+name+'_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=url,sha256=None,PDF_pages=[]),dest)
 rows.append(dict(URL=url,history_path=dest,history_SHA256=sha(dest),status=h['status']))
write('data/metadata/E914_pointer_discovery_preparation.json',dict(utc=now(),registered=False,executed=False,
 proposed_query='site:unifr.ch "DIVA-HisDB"',proposed_max_queries=1,proposed_max_header_records=5,
 no_open_click_GET_retry_redirect_or_asset_by_draft=True,known_candidate_not_fresh_discovery=True,
 institutional_domain_role='PROPOSED_PRIMARY_DOMAIN_FILTER_NOT_AUTHENTICATED_CURRENT_PROVIDER',
 rationale='E913unverifiedliteralroute unavailable/noheaders or body; a new exact metadata-discovery query may provide a current literal documentarypointer without guessingaliases or retryingoldroute.',
 histories=rows,manual_completed_entries=['E913','E912','E487','E488','LR045','LR046'],
 manual_review='E913completefailure/oldURLclosed/no HTTPstatus or cause inferred; H012untested and ink/region/scale support missing. Existing IAM/CATMuS/historicalsource limits unchanged.',
 bounded_index_manual_review_not_firstuse_pristine_independence=True,
 source_final='results/E913/v1/independent_audit.json',source_final_SHA256=sha('results/E913/v1/independent_audit.json'),
 source_seal='results/E913/report_artifact_manifest.json',source_seal_SHA256=sha('results/E913/report_artifact_manifest.json'),
 no_new_network_sourcebody_image_native_model_or_holdout=True,
 new_outcome_informed_scope_not_fallback_or_repaired_result_inside_E913=True))
brief='''# E914 design brief — one institutional-domain pointer discovery question

20October2026 America/Chicago. DRAFT / NOT REGISTERED / NOT EXECUTED.

E913completeattempt yielded no usableHTML/headers/body/parseroutputs; primary
unassessed/no datasetabsence or wirecause inference. Its exactURLscopeclosed,
no retry/guessedalias/TLS-runtime/proxyrepair. Newsource-informed planning may
ask a DISTINCT metadata-discovery question for the declaredcandidateDIVA-HisDB.

Proposed ONE query: site:unifr.ch "DIVA-HisDB". Domain is a proposedprimary
institutionalfilter, not a proven currentdatasetprovider. Maximumfirst5returned
headerrecords, preserveorder/duplicates/metadata/snippets/exposure/uncertainty.
No fallbackquery/broadening, webopen/click/ordinaryGET/asset/example/nativebody.
If no eligiblepointer, retain negative/unknown without claimingworkabsence.

Historylookups literalroot https://www.unifr.ch/ and oldclosedroute/noPDFpages
prepared plus completedE913/E912/source-readiness review. Boundedindex/manual
misses cannot provefirstuse/pristine/copyindependence. Knowncandidate and old
route exposure retained. This is not a freshindependentdataset discovery or a
fallback withinE913. Before execution register/freeze exactquery/toolarguments/
responsecapture/finiteheadereligibility/sourceorder/reading/caps and independently
qualifyreceipt/headerinterpretation. Explicitly distinguish a searchsnippet from
fullproviderpage, paper, release, asset, annotationtruth or officialauthentication.

Only a later separately history-gated registeredpage-readscope may follow any
selectedliteralpointer. Do not follow allheaders or silentlychoosealaterprettier
source. Search result exposure is development/documentary, not pristine future
evaluation. H012untested, E912unsafeendpointshortcut and earlierclosednegative
gates remain. Plain-language report/state/log/seal/localcommits; allprojectlocal,
raw/checksums/witnesses/uncertainty/splits/exposure/holdout/LFS/map preserved.
No contact/signup/push/publish/cloud/reset/model/native values. GoalACTIVE
toward~1%authorizedreplenishedremaining/latest79%, finish/checkpointreserve.
'''
with local('experiments/E914_design_brief.md').open('xb')as f:f.write(brief.encode('utf8'))
print('E914newmetadataquery draft/history only; oldrouteclosed/no network.')
