from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
cp='logs/resume_20261019_checkpoint_145.json';c=read(cp)
assert c['closed_scopes']==229 and c['total_original_P0_partial_scopes']==17 and c['completed_technical_nonpass_scopes']==['E901']and not c['active_owned_experiments']
a=read('results/E929/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='NOT_READY_SOURCE_OR_IDENTITY'and a['prediction_pass']is None
assert not local('results/E917/v1/independent_audit.json').exists()
paths=['experiments/E930_design_brief.md','tools/prepare_E930_continuity_OP.py',cp,'reports/E929_ORIGINAL_RECORD_UNAVAILABLE_REPORT.md','results/E929/v1/independent_audit.json','results/E929/report_artifact_manifest.json','reports/E926_CITING_WORK_GT_NEGATIVE_REPORT.md','reports/E912_JOINING_UNCERTAINTY_REPORT.md','experiments/E912_JOINING_UNCERTAINTY_PROTOCOL.md','tools/E912_connector.py','tools/E912_connector_reference.py','reports/E708_RESEARCH_DECISION_NOTE.md']
write('data/metadata/E930_continuity_preparation.json',dict(utc=now(),registered=False,executed=False,source_free=True,retrieval_history_rule_inapplicable_no_URL_page_or_source_read=True,premise='E926 already-read method continuity concern is an inference; E912 exact local-feature kernels unchanged and endpoint shortcut invalid.',named_capability='Test universal preservation of absence of E912 d2/c4 feature under a specified unary plus four-neighbor continuity objective',not_full_published_HBA_or_Laplacian_Canny_replication=True,old_E912_3x3_shape_feature_exposure_disclosed=True,all_actual_optima_including_ties_required=True,reference_implementation_not_independent_human_or_data=True,no_native_or_protected_bodies=True,proposed_weights=[0,1,2],owned_latent_mask=365,owned_bridge_mask=367,bindings={p:sha(p)for p in paths}))
print('E930 named continuity-preservation diagnostic prepared, source-free draft only.')
