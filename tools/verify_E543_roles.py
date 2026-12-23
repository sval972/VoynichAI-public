from pathlib import Path
from math import floor,ceil
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E543_preregistration.json');verify_bindings(p['bindings']);freeze=load('data/metadata/E543_observation_freeze_v1.json');verify_bindings(freeze['bindings']);o=Path('results/E543/v1');prepared=load(o/'prepared_contexts.json');obs=load('data/metadata/E543_central_roles_observations.json');exposure=load('data/metadata/E543_native_exposure_record.json');assert len(prepared)==len(obs['contexts'])==len(exposure['views'])==5;split=load('data/metadata/folio_split.json');pixels=0;eligibles=[];unknown=[];ordinary=[]
for view,generated,note,event in zip(p['views'],prepared,obs['contexts'],exposure['views']):
    identity=view['identity'];assert identity==generated['identity']==note['identity']==event['identity'];assert event['manual_views']==1 and event['image_sha256']==sha(view['image_path']);assert all(split[g]['split']=='train' for g in view['covered_TRAIN_groups']);x0,y0,x1,y1=view['object_raw_box'];w,h=x1-x0,y1-y0;box=[floor(x0-w/2),floor(y0-h/2),ceil(x1+w/2),ceil(y1+h/2)];assert box==view['frozen_context_box']==generated['box']
    with Image.open(view['source']) as im:assert list(im.size)==view['source_dimensions'];original=np.asarray(im)
    with Image.open(view['image_path']) as im:crop=np.asarray(im);assert list(im.size)==generated['size']
    assert np.array_equal(crop,original[box[1]:box[3],box[0]:box[2]]) and hashlib.sha256(crop.tobytes()).hexdigest()==generated['decoded_RGB_bytes_sha256'];pixels+=crop.shape[0]*crop.shape[1]
    groups=note['writing_groups'];assert len(groups)<=4 and all(r['style'] in ['MAIN_SCRIPT_LIKE','ORDINARY_SCRIPT_LIKE','UNCLEAR'] and r['extent'] in ['COMPLETE_VISIBLE','PARTIAL_OR_UNKNOWN'] for r in groups)
    good=[r for r in groups if r['style']=='MAIN_SCRIPT_LIKE' and r['extent']=='COMPLETE_VISIBLE' and r['inside_central_compartment'] is True and r['detached_group'] is True and r['other_depiction_competing'] is False]
    possible=[r for r in groups if r['style'] in ['MAIN_SCRIPT_LIKE','UNCLEAR'] and r['inside_central_compartment'] is not False and r['detached_group'] is not False and r['other_depiction_competing'] is not True and r not in good]
    if good:eligibles.append(identity)
    elif possible or not note['inventory_complete'] or not note['central_compartment_coverage_adequate']:unknown.append(identity)
    if any(r['style']=='ORDINARY_SCRIPT_LIKE' and r['detached_group'] is True and r['inside_central_compartment'] is True for r in groups):ordinary.append(identity)
P1='PASS_OBSERVER_CLASSIFICATION_ONLY' if ordinary else 'UNKNOWN' if unknown else 'FAIL';P2='PASS_CANDIDATE_ONLY' if len(eligibles)>=2 else 'UNKNOWN' if len(eligibles)+len(unknown)>=2 else 'FAIL_WITHIN_FIXED_CONTEXTS';grades=dict(P1=P1,P2=P2,ordinary_note_contexts=ordinary,eligible_mainlike_caption_contexts=eligibles,unknown_contexts=unknown,no_semantic_or_dated_hand_binding=True)
dump(o/'independent_geometry_role_audit.json',dict(status='pass_computational_not_visual_replication',contexts=5,source_pixels_in_crops_checked=pixels,native_manual_views=5,shared_JPEG_codec_disclosed=True,prior_exposures_and_failures_unchanged=True,grades=grades));dump(o/'grades.json',grades)
