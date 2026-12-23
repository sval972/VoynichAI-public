"""Exact next-window history and metadata identity, no render/view or newexperiment."""
from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
a=read('results/E909/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P2']=='COMPLETE_WINDOW'
limit=read('data/metadata/E909_date_measurement_limit_addendum.json');assert limit['stronger_publication_imprint_year_claim']=='UNESTABLISHED'
prior=read('results/E908/v1/independent_audit.json');assert prior['PDF_metadata_agree']and not prior['PDF_XML_counts_agree']
raw='data/raw/asset_bytes/E907/0_entity.bin';h=sha(raw)
assert h=='a8bd8c50c6c9ad0ec610002ce98b9ca0c7a3b7dc1aaeb23d6286fe0ca4ecb6a5'
url='https://archive.org/download/americanmedicina00mill/americanmedicina00mill.pdf';pages=list(range(9,25))
history='data/metadata/E910_PDF_9_24_source_history.json'
p=subprocess.run([sys.executable,'-B','-X','utf8',str(local('tools/lookup_source_history.py')),
 '--url',url,'--sha256',h,'--pages']+[str(n)for n in pages]+['--output',history],cwd=R,capture_output=True,timeout=30)
assert p.returncode==0
v=subprocess.run(['rg','-l','--glob','*.md','americanmedicina00mill','reports'],cwd=R,capture_output=True,text=True,timeout=15)
assert v.returncode in [0,1];hits=v.stdout.splitlines();assert len(hits)<=30
write('data/metadata/E910_source_order_discovery_preparation.json',dict(utc=now(),registered=False,executed=False,
 PDF_source=raw,PDF_bytes=local(raw).stat().st_size,PDF_SHA256=h,source_lineage='derivative',URL=url,
 fixed_physical_PDF_pages=pages,PDF_page_count=1092,
 origin_final='results/E909/v1/independent_audit.json',origin_final_SHA256=sha('results/E909/v1/independent_audit.json'),
 origin_seal='results/E909/report_artifact_manifest.json',origin_seal_SHA256=sha('results/E909/report_artifact_manifest.json'),
 date_measurement_addendum='data/metadata/E909_date_measurement_limit_addendum.json',date_measurement_addendum_SHA256=sha('data/metadata/E909_date_measurement_limit_addendum.json'),
 geometry_final='results/E908/v1/independent_audit.json',geometry_final_SHA256=sha('results/E908/v1/independent_audit.json'),
 independent_pypdf_geometry=prior['PDF']['pages'][8:24],independent_Poppler_geometry=prior['reference_PDF']['pages'][8:24],
 history_path=history,history_SHA256=sha(history),history_status=read(history)['status'],
 manual_literal_ID_completed_report_candidates=hits,
 known_exposure='E905catalogue/E906metadata/E907bytes/E908allpagegeometry-selectedXML/E909physicalPDF1–8. New9–24pixels/body notviewed. No suitable specimen/name control admitted.',
 manual_review='Known E905–E909 completed reports reviewed; bounded index and exact-ID report search cannot prove firstuse/pristine/copy/model independence.',
 closed_scopes='All E909views1–8 and original date predicate closed; no rerender/date criterion repair. E908count/alignment failure unchanged. No oldCurtis/other source scope reopened.',
 proposed_role='EXTERNAL_BOOK_DISCOVERY_EXPOSED_NOT_NATIVE_HOLDOUT_OR_INDEPENDENT_MODEL_EVALUATION',
 no_render_OCR_text_body_image_model_threshold_native_or_holdout_access=True,
 no_default_larger_window_without_suitable_pair_or_documented_locator=True))
write('logs/E909_local_git_approval_timeout_20261020.json',dict(utc=now(),
 operation='git add --pathspec-from-file=tmp/E909_closure_pathspec.bin --pathspec-file-nul',
 original_tool_outcome='Automatic permission approval review did not finish before its deadline; process creation rejected before launch, no stated safety concern.',
 calling_functions_cell='2291',readonly_followup='Git index empty and original closure changes untracked/modified; HEAD still frozen releasef26524b75.',
 retry_authorized_by_tool=True,single_retry_staging_exit_code=0,subsequent_commit_exit_code=0,closure_commit='1d62dd5e3',
 recovered=True,no_additional_experiment_partial_or_source_rerun=True,no_user_permission_question_or_policy_bypass=True))
print('E910 literal next-window history prepared; no view/render; Git approval timeout recovery recorded.')
