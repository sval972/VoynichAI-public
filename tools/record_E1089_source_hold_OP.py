"""Preserve unused launched release and explicit pre-source hold; no experiment."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as io
assert io.verify();g=io.guard('OP_E1089_launch_gate_v1');assert io.read('data/metadata/E1090_process_outcome.json')['primary']is True
paths=[io.BASE+'/'+p for p in ['font_config.json','font_run','font_audit.json','font_gate_decision.json','raster_config.json','raster_run','raster_audit.json','rasters','captures','source_view_intent.json','view','observation.json','reading']];assert all(not io.local(p).exists()for p in paths)
pins=[io.FREEZE,io.BASE+'/launch_permit.json','logs/storage_resume_2026_10_03/OP_E1089_launch_gate_v1_guard.json','reports/E1090_NESTED_FONT_SCOPE_DIAGNOSTIC_REPORT.md','data/metadata/E1090_process_outcome.json','logs/resume_20261019_checkpoint_303.json']
io.write('data/metadata/E1089_source_hold_after_E1090.json',dict(utc=io.now(),status='HELD_BEFORE_SOURCE_CALLBACKS',reason='E1090 demonstrates nested-Form fonts omitted by the page-level pypdf inventory. Existing successful cases do not establish independently complete source-font coverage.',source_font_render_view_APIs=0,source_image_calls=0,human_pixel_emissions=0,currently_absent_unexecuted_paths=paths,not_original_partial=True,unused_source_budget_not_retried=True,old_freeze_code_results_and_launch_preserved=True,required_before_source='Explicit prospective amendment and independently qualified coverage safeguard/new release; no silent frozen-path edits.',bindings={p:io.sha(p)for p in pins}));print('E1089 unused launched release/zero source stages/explicit coverage hold retained; no source or originalpartial.')
