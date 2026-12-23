from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E548_preregistration.json');verify_bindings(p['bindings']);check_guard('E548_FIXED_PRIMARY_FULL_VIEW_READINESS')
target=Path('data/metadata/E548_full_view_observation.json');assert not target.exists()
dump(target,dict(recorded_utc=datetime.now(timezone.utc).isoformat(),coarse_frame_compatible=True,observation='Upright parchment-like page with several horizontal groups of repeated loop and raised-stroke writing; visible page edges and binding at left. Coarse layout compatible with manuscript text-page metadata. Greenish areas and red drawn marks present, not identified or dated. No characters or words read or recorded.',observer='root, one primed nonexpert; no independent paleographic judgment',P1_observer='PASS_COARSE_LAYOUT_ONLY',folio_identity_visually_proved=False,source_path=p['primary_path'],source_SHA256=sha(p['primary_path']),views=1,requested_detail='original',source_dimensions=[2972,3766],tool_reported_display_dimensions=[2816,3568],tool_reported_resize=True,UI_pixel_scale_not_measured=True,covered_original_TRAIN_group='f1',left_edge_adjacent_leaf_fragment='Visible pale strip with no text interpreted; ownership not inferred',holes_and_possible_underlayers='No text or ownership interpreted',no_OCR_transcription_or_lexical_assignment=True,remaining_fixed_manual_views=4))
freeze=Path('data/metadata/E548_stage_A_observation_freeze.json');assert not freeze.exists()
paths=[target.as_posix(),'tools/record_E548_full_view.py','results/E548/v1/full_view_readiness.json']
dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_stage_B_views=True,observation_script_written_after_view=True,bindings={s:sha(s) for s in paths}))
