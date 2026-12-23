from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
import sys
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ('preregistration','code_freeze','observations_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E722_'+n+'.json')['bindings'])
p=load('data/metadata/E722_preregistration.json');out=Path('results/E722/v1');binding=load(out/'view_source_binding.json');view=load(out/'view_receipt.json');obs=load(out/'visual_observations.json')
assert sha(p['source'])==p['expected_source_sha256']==binding['source_sha256']==obs['source_sha256']
old=next(r for r in load('results/E045/v1/acquisition.json')['images'] if r['page']=='f88r')
assert old['path']==p['source'] and old['sha256']==p['expected_source_sha256'] and old['url']==load('results/E721/v1/source_selection.json')['image_uri']
assert old['viewing_envelope']==p['envelope']==load('data/metadata/E045_visual_exposure.json')['viewing_envelopes']['f88r']==[218,150,2496,3585]
with Image.open(p['source']) as im:
    assert list(im.size)==[2714,3735] and im.mode=='RGB' and im.format=='JPEG';im.load();original=np.asarray(im)
with Image.open(binding['view_path']) as im:
    assert list(im.size)==[2278,3435] and im.mode=='RGB' and im.format=='PNG';im.load();extracted=np.asarray(im)
expected=original[150:3585,218:2496,:]
assert np.array_equal(expected,extracted) and expected.size==2278*3435*3
assert sha256(extracted.tobytes()).hexdigest()==binding['view_pixel_sha256']==obs['view_pixel_sha256']
assert sha(binding['view_path'])==binding['view_sha256']==view['view_sha256']==obs['view_sha256']
assert binding['fixtures']==6 and binding['exhaustive_fixture_rectangles']==150 and binding['views_so_far']==0
assert binding['network_requests']==view['network_requests']==obs['network_requests']==0
assert view['view_index']==view['view_cap']==obs['views']==p['view_cap']==1
assert view['detail']=='original' and view['displayed_dimensions']==[2278,3435] and view['no_additional_crop_or_zoom']
assert p['known_prior_page_exposure'] and binding['known_prior_page_exposure'] and view['source_page_previously_exposed'] and view['source_transcriptions_primed']
assert obs['target']==p['target']=='f88r.13' and obs['split']=='train' and obs['physical_group']=='f88'
assert obs['P1']=='PASS_DESCRIPTIVE_ZONE_SEPARATION' and obs['P2']=='UNKNOWN' and obs['P3']=='NOT_READY'
for field in ('unique_candidate_cluster','unique_candidate_drawing','target_physical_literal_reading','historical_plant_name','modern_taxon','sounds','native_meaning'):assert obs[field] is None
assert not obs['physical_character_identity_certified'] and not obs['drawing_ownership_certified'] and not obs['source_pixels_changed']
assert obs['one_view_scope_closed'] and obs['additional_detail_views']==obs['new_crops_after_view']==obs['external_queries_after_view']==0
assert len(obs['candidate_localization_alternatives'])==2
for region in obs['prose_zones']+obs['candidate_localization_alternatives']:
    l,t,r,b=region['view_rectangle_approx'];assert 0<=l<r<=2278 and 0<=t<b<=3435
    assert region['source_rectangle_approx']==[l+218,t+150,r+218,b+150]
cue=load('results/E721/v1/primed_source_cues.json')
assert all(cue['candidate_source_rows'][s]['text_without_comments']==obs['primed_inputs'][s+'_literal']=='oram' for s in ('ZL','IT'))
assert obs['primed_inputs']['ordinal_in_source_label_list']==8 and not obs['primed_inputs']['physical_reading_order_verified']
assert datetime.fromisoformat(p['utc'])<datetime.fromisoformat(binding['utc'])<datetime.strptime(view['observed_tool_clock_utc'],'%Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc)<datetime.fromisoformat(obs['utc'])
dump(out/'independent_audit.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),fixtures=6,exhaustive_fixture_rectangles=150,source_bytes=Path(p['source']).stat().st_size,source_dimensions=[2714,3735],view_dimensions=[2278,3435],RGB_values_checked=int(expected.size),all_extracted_pixels_equal_original_approved_envelope=True,source_mapping_rectangles=len(obs['prose_zones'])+len(obs['candidate_localization_alternatives']),requests=0,views=1,P1=obs['P1'],P2=obs['P2'],P3=obs['P3'],no_physical_literal_taxon_or_meaning_certified=True,source_previously_exposed=True,scope_closed=True,limits='Independent NumPy pixel slicing/source-binding/coordinate and budget replay; not independent visual, palaeographic, botanical or semantic certification.'))
print(load(out/'independent_audit.json'))
