from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for path in ['data/metadata/E568_view_binding.json','data/metadata/E568_view_output_freeze.json','data/metadata/E568_observation_freeze.json']:verify_bindings(load(path)['bindings'])
check_guard('E568_PREPARE_TWO_FIXED_BAND_SHEETS');p=load('data/metadata/E568_view_binding.json');o=load('results/E568/views/prepared_inventory.json');specs={r['identity']:r for r in p['additional_sources']};raws={};count=0
for r in p['additional_sources']:
    if r['admitted_for_views']:
        with Image.open(r['raw_path']) as im:im.load();raws[r['identity']]=np.asarray(im,dtype=np.uint16).copy()
for sheet in o['rows']:
    assert [r['identity'] for r in sheet['details']]==p['fixed_order']
    with Image.open(sheet['sheet_path']) as image:
        assert sha(sheet['sheet_path'])==sheet['sheet_SHA256'] and list(image.size)==sheet['sheet_dimensions']
        for d,place in zip(sheet['details'],sheet['placements']):
            if not d['admitted']:assert d['raw_u16_path'] is None and place['panel_box'] is None and not specs[d['identity']]['admitted_for_views'] and np.all(np.asarray(image.crop(place['cell_box']))==255);continue
            pixels=np.load(d['raw_u16_path'],allow_pickle=False);assert pixels.dtype==np.uint16
            if not d.get('reference_reused_unchanged'):
                x0,y0,x1,y1=d['mapped_box'];expected=raws[d['identity']][y0:y1,x0:x1];assert np.array_equal(pixels,expected) and sha(d['raw_u16_path'])==d['raw_u16_SHA256']
            low=d['low'];high=d['high'];view=np.array([[max(0,min(high-low,int(v)-low))*255//(high-low) for v in row] for row in pixels],np.uint8);upright=np.asarray(Image.fromarray(view).transpose(Image.Transpose.ROTATE_270));factor=place['factor'];panel=np.repeat(np.repeat(upright,factor,0),factor,1);actual=np.asarray(image.crop(place['panel_box']));assert all(np.array_equal(actual[:,:,j],panel) for j in range(3));count+=pixels.size
obs=load('data/metadata/E568_manual_observations.json');assert obs['manual_views']==len(o['rows'])==2 and obs['view_budget_exhausted'] and obs['IR_label_not_manually_viewed'] and obs['physical_connection_remains_unknown'] and obs['optical_extension_closed_without_replacement'];dump(Path('results/E568/independent_view_audit.json'),dict(status='pass_fixed_band_crop_display_and_placeholder',sheets=2,crop_pixel_comparisons=int(count),IR_no_data_panel=True,independent_Pillow_raw_and_scalar_tone_rotation_checks=True,shared_Pillow_primitives_disclosed=True,no_physical_layer_or_translation_claim=True));print(dict(status='pass',pixels=int(count)))
