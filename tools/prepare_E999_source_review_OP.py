from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
assert read('logs/resume_20261019_checkpoint_214.json')['closed_scopes']==298
uri='https://ufal.mff.cuni.cz/muscima';h=drive('data/metadata/OP006_source_history_index.json',dict(url=uri,sha256=None,PDF_pages=None),'data/metadata/E999_proposed_namespace_history.json')
review=['reports/RESEARCH_DECISION_AFTER_E998.md','reports/E998_PREDICTIVE_LIMITS_ADDENDUM.md','reports/E997_DIRECTION_AND_PREDICTION_ADDENDUM.md','reports/LR045_HISTORICAL_BENCHMARK_READINESS_REPORT.md','reports/LR046_OPEN_MEDIEVAL_BENCHMARK_READINESS_REPORT.md','reports/E913_ANNOTATION_ROUTE_REPORT.md','reports/E914_INSTITUTIONAL_POINTER_REPORT.md','reports/E915_NAMED_WEBSITE_ANCHOR_REPORT.md','reports/E919_ANNOTATION_METHODS_UNAVAILABLE_REPORT.md','reports/RESEARCH_DECISION_AFTER_E930.md','reports/E437_PINNED_TRAIN_TRACING_METADATA_REPORT.md']
write('data/metadata/E999_source_review.json',dict(utc=now(),proposed_namespace=uri,candidate_status='AGENT_PROPOSED_UNVERIFIED_ANNOTATION_RESOURCE',proposed_query='site:ufal.mff.cuni.cz "MUSCIMA++" masks annotations',proposed_domain_filter=['ufal.mff.cuni.cz'],max_search_calls=1,no_open_click_GET_PDF_image_or_download_by_scope=True,history_status=h['status'],history_index_misses_not_firstuse_or_pristine_proof=True,manual_review_bindings={p:sha(p)for p in review},closed_DIVA_IAM_CATMUS_Fontana_and_historical_source_scopes_not_reopened=True,not_a_known_cipher_project_or_generic_library_author_search=True,object_mask_role_not_verified_and_no_native_comparability_admission=True,no_new_source_native_image_feature_or_holdout=True))
print('E999 proposed annotation namespace history/manual review retained; no external call or source fact established.')
