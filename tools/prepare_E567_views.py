from pathlib import Path
from datetime import datetime,timezone
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.imaging.single_strip_u16 import decode
from src.imaging.mapped_context_view import fixed_interval,compare_sheet
p=load('data/metadata/E567_preregistration.json');verify_bindings(p['bindings']);b=load('data/metadata/E567_mapped_bound_freeze.json');verify_bindings(b['bindings']);check_guard('E567_QUALIFIED_MAPPED_BOUNDS');out=Path('results/E567/v1');out.mkdir(parents=True,exist_ok=False);raw,meta=decode(p['raw_optical_path']);assert hashlib.sha256(raw.tobytes()).hexdigest()==load('results/E564/v1/working_frames.json')[0]['decoded_uint16_sample_sha256'];rows=[]
for kind in ['context','core']:
    geometry=b['mapped_boxes'][kind];x0,y0,x1,y1=geometry['containing_pixel_box'];pixels=raw[y0:y1,x0:x1].copy();native=out/(kind+'_native_u16.npy');np.save(native,pixels);view=fixed_interval(pixels,p['fixed_low'],p['fixed_high']);display=out/(kind+'_fixed_tone_native_orientation.png');Image.fromarray(view).save(display)
    with Image.open(p['source_'+kind+'_path']) as source:source.load();assert source.mode=='RGB';sheet,placements=compare_sheet(source,view,2 if kind=='context' else 4,1 if kind=='context' else 2,'TRAIN f1r / 1603 / '+kind+' / appearance only')
    sheetpath=out/(kind+'_comparison_sheet.png');sheet.save(sheetpath);rows.append(dict(kind=kind,geometry=geometry,raw_u16_path=native.as_posix(),raw_u16_SHA256=sha(native),raw_sample_SHA256=hashlib.sha256(pixels.tobytes()).hexdigest(),raw_dimensions=[pixels.shape[1],pixels.shape[0]],fixed_tone_path=display.as_posix(),fixed_tone_SHA256=sha(display),display_low=p['fixed_low'],display_high=p['fixed_high'],pixels_at_or_below_low=int((pixels<=p['fixed_low']).sum()),pixels_at_or_above_high=int((pixels>=p['fixed_high']).sum()),comparison_sheet=sheetpath.as_posix(),comparison_sheet_SHA256=sha(sheetpath),sheet_dimensions=list(sheet.size),placements=placements))
del raw;inventory=out/'prepared_inventory.json';freeze=Path('data/metadata/E567_prepared_output_freeze.json');assert not inventory.exists() and not freeze.exists();dump(inventory,dict(status='TWO_FIXED_COMPARISON_SHEETS_READY',annotation_id='1603',rows=rows,manual_views_so_far=0,no_affine_resampling_or_pixelwise_ink_claim=True));paths=[s.as_posix() for s in out.rglob('*') if s.is_file()];dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_manual_views_and_independent_pixel_audit=True,bindings={s:sha(s) for s in paths}));print(dict(status='ready',sheets=[(r['comparison_sheet'],r['sheet_dimensions']) for r in rows]))
