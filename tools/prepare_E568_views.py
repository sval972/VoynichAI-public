from pathlib import Path
from datetime import datetime,timezone
import sys,unittest,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.single_strip_u16 import decode
from src.imaging.mapped_context_view import fixed_interval
from src.imaging.fixed_band_sheet import make_sheet
p=load('data/metadata/E568_view_binding.json');verify_bindings(p['bindings']);suite=unittest.defaultTestLoader.discover('tests',pattern='test_fixed_band_sheet.py');test=unittest.TextTestRunner(verbosity=2).run(suite);assert test.wasSuccessful() and test.testsRun==4;out=Path('results/E568/views');out.mkdir(parents=True,exist_ok=False);admitted=[r for r in p['additional_sources'] if r['admitted_for_views']];cache={};rows=[]
for r in admitted:
    raw,meta=decode(r['raw_path']);assert hashlib.sha256(raw.tobytes()).hexdigest()==r['sample_SHA256'];cache[r['identity']]=raw
for kind in ['context','core']:
    entries=[];details=[];reference=p['reference'];pixels=np.load(reference['crops'][kind],allow_pickle=False);tone=reference['tone'];view=fixed_interval(pixels,tone['low_value'],tone['high_value']);entries.append(dict(label='MB450RB_001 / fixed display',view=view));details.append(dict(identity=reference['identity'],admitted=True,raw_u16_path=reference['crops'][kind],reference_reused_unchanged=True,low=tone['low_value'],high=tone['high_value']))
    for r in p['additional_sources']:
        if not r['admitted_for_views']:entries.append(dict(label=r['identity']+' / GEOMETRY REFUSED / NOT VIEWED',view=None));details.append(dict(identity=r['identity'],admitted=False,raw_u16_path=None));continue
        x0,y0,x1,y1=r['mapped_boxes'][kind]['containing_pixel_box'];pixels=cache[r['identity']][y0:y1,x0:x1].copy();path=out/(r['identity']+'_'+kind+'_native_u16.npy');np.save(path,pixels);tone=r['tone'];view=fixed_interval(pixels,tone['low_value'],tone['high_value']);png=out/(r['identity']+'_'+kind+'_fixed_tone_native_orientation.png');Image.fromarray(view).save(png);entries.append(dict(label=r['identity']+' / fixed display',view=view));details.append(dict(identity=r['identity'],admitted=True,raw_u16_path=path.as_posix(),raw_u16_SHA256=sha(path),raw_dimensions=[pixels.shape[1],pixels.shape[0]],fixed_tone_path=png.as_posix(),low=tone['low_value'],high=tone['high_value'],pixels_at_or_below_low=int((pixels<=tone['low_value']).sum()),pixels_at_or_above_high=int((pixels>=tone['high_value']).sum()),mapped_box=r['mapped_boxes'][kind]['containing_pixel_box']))
    if admitted:
        sheet,placements=make_sheet(entries,1 if kind=='context' else 2,'TRAIN f1r /1603 / '+kind+' / labels only, uncalibrated appearance');path=out/(kind+'_fixed_band_comparison.png');sheet.save(path);rows.append(dict(kind=kind,sheet_path=path.as_posix(),sheet_SHA256=sha(path),sheet_dimensions=list(sheet.size),details=details,placements=placements))
cache.clear();target=out/'prepared_inventory.json';dump(target,dict(status='TWO_FIXED_SHEETS_READY' if admitted else 'NO_NEW_SUPPORTED_BAND_NO_VIEWS',rows=rows,manual_views=0,new_supported_labels=[r['identity'] for r in admitted]));paths=[s.as_posix() for s in out.rglob('*') if s.is_file()];freeze=Path('data/metadata/E568_view_output_freeze.json');assert not freeze.exists();dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_manual_observations_and_independent_crop_audit=True,bindings={s:sha(s) for s in paths}));print(dict(status='ready',sheets=[(r['sheet_path'],r['sheet_dimensions']) for r in rows]))
