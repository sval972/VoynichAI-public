from pathlib import Path
import sys,math,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for path in ['data/metadata/E567_preregistration.json','data/metadata/E567_prepared_output_freeze.json','data/metadata/E567_observation_freeze.json']:verify_bindings(load(path)['bindings'])
check_guard('E567_PREPARE_FIXED_OPTICAL_VIEWS');p=load('data/metadata/E567_preregistration.json');b=load('data/metadata/E567_mapped_bound_freeze.json');o=load('results/E567/v1/prepared_inventory.json');matrix=p['annotation_to_optical_candidate_matrix'];count=0
with Image.open(p['raw_optical_path']) as im:im.seek(0);im.load();assert im.n_frames==1;raw=np.asarray(im,dtype=np.uint16).copy()
for r in o['rows']:
    kind=r['kind'];box=p['source_'+kind+'_box'];x0,y0,x1,y1=box;corners=[(x0-.5,y0-.5),(x1-.5,y0-.5),(x1-.5,y1-.5),(x0-.5,y1-.5)];mapped=[[row[0]*x+row[1]*y+row[2] for row in matrix] for x,y in corners];bounds=[min(x[0] for x in mapped)+.5,min(x[1] for x in mapped)+.5,max(x[0] for x in mapped)+.5,max(x[1] for x in mapped)+.5];enclosing=[math.floor(bounds[0]),math.floor(bounds[1]),math.ceil(bounds[2]),math.ceil(bounds[3])];assert enclosing==r['geometry']['containing_pixel_box']==b['mapped_boxes'][kind]['containing_pixel_box'];a,c,d,e=enclosing;pixels=raw[c:e,a:d];stored=np.load(r['raw_u16_path'],allow_pickle=False);assert stored.dtype==np.uint16 and np.array_equal(stored,pixels) and hashlib.sha256(stored.tobytes()).hexdigest()==r['raw_sample_SHA256'];low=p['fixed_low'];high=p['fixed_high'];expected=np.array([[min(high-low,max(0,int(v)-low))*255//(high-low) for v in row] for row in pixels],np.uint8)
    with Image.open(r['fixed_tone_path']) as im:assert im.mode=='L';actual=np.asarray(im).copy()
    assert np.array_equal(expected,actual) and int((pixels<=low).sum())==r['pixels_at_or_below_low'] and int((pixels>=high).sum())==r['pixels_at_or_above_high'];places=r['placements']
    with Image.open(p['source_'+kind+'_path']) as im:source=np.asarray(im).copy()
    left=np.repeat(np.repeat(source,places['source_factor'],0),places['source_factor'],1);upright=np.asarray(Image.fromarray(expected).transpose(Image.Transpose.ROTATE_270));right=np.repeat(np.repeat(upright,places['optical_factor'],0),places['optical_factor'],1)
    with Image.open(r['comparison_sheet']) as im:
        assert list(im.size)==r['sheet_dimensions'] and np.array_equal(np.asarray(im.crop(places['source_display_box'])),left);panel=np.asarray(im.crop(places['optical_display_box']));assert all(np.array_equal(panel[:,:,channel],right) for channel in range(3))
    count+=pixels.size
obs=load('data/metadata/E567_manual_observations.json');assert obs['manual_views']==2 and obs['annotation_id']=='1603' and obs['P1_coarse_same_body_compatibility'] in {'YES','NO','UNKNOWN'} and obs['P2_visible_upper_body_connector'] in {'CLEAR_VISIBLE_PATH','NO_CLEAR_VISIBLE_PATH_AT_THIS_BAND_DISPLAY','UNKNOWN'} and obs['not_physical_absence_pen_order_primitive_units_or_translation'];dump(Path('results/E567/independent_crop_display_audit.json'),dict(status='pass_scoped_mapped_crop_and_fixed_display',native_optical_pixels_checked=int(count),sheets=2,manual_views=2,independent_scalar_corners_interval_and_Pillow_raw_checks=True,shared_Pillow_decode_and_rotation_disclosed=True,no_affine_resampling_or_physical_gap_claim=True));print(dict(status='pass',pixels=int(count)))
