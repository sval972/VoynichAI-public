from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as old
from tools import E1091_io as graph
from tools.E1091_lifecycle import completed
assert completed()['primary']is True and graph.source_untouched();old.guard('OP_E1091_checkpoint304_v1')
paths=['experiments/E1089_PROSPECTIVE_FONT_GRAPH_GATE_AMENDMENT_v1.md','experiments/E1089_FIXED_PAGE_TWO_GRAPHIC_LABEL_PAIR_PROTOCOL.md',old.SPEC,old.FREEZE,graph.SPEC,graph.FREEZE,'results/E1091/report_artifact_manifest.json','data/metadata/E1091_process_outcome.json','data/metadata/E1091_exposure_log.json','results/E1091/v1/independent_audit.json','results/E1091/v1/reading/return.json','results/E1091/v1/reading/intent.json','results/E1091/v1/reading/common_ascii.txt','results/E1091/v1/reading/original_tool_return.json','logs/storage_resume_2026_10_03/OP_E1091_final_v1_guard.json','logs/storage_resume_2026_10_03/OP_E1091_reading_return_v1_guard.json','logs/storage_resume_2026_10_03/OP_E1091_closure_v1_guard.json','logs/resume_20261019_checkpoint_304.json']
old.write('data/metadata/E1089_companion_definition_v1.json',dict(utc=old.now(),purpose='Implement prospectively registered complete-graph prerequisite before original fixed E1089 phases.',bindings={p:old.sha(p)for p in paths},actual_observed_font_count_not_a_new_admission_threshold=True,prior_source_graph_workers=2,prior_E1089_own_source_font_workers=0,prior_source_rasters_or_images=0,source_role='SOURCE_GUIDED_DEVELOPMENT',no_new_source_registration_or_profile_change=True));print('E1089 companion definition pins completed E1091 proof; no old source/image callback or source graph rerun.')
