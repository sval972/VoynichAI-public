from pathlib import Path
from collections import deque
import sys,math,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E554_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E554_code_stage_binding.json')['bindings']);verify_bindings(load('data/metadata/E554_native_input_binding.json')['bindings']);verify_bindings(load('data/metadata/E554_native_output_binding.json')['bindings']);verify_bindings(load('data/metadata/E554_observation_freeze.json')['bindings']);saved=load('results/E554/v1/native_paths.json');assert len(saved['rows'])==8;frames={};pixels_checked=0;paths_checked=0
for case,row in zip(p['cases'],saved['rows']):
    assert row['annotation_id']==case['annotation_id'] and row['image_id']==case['image_id'] and sha(row['source_TIFF_path'])==row['source_TIFF_SHA256']
    if case['image_id'] not in frames:
        with Image.open(row['source_TIFF_path']) as image:image.seek(0);image.load();assert image.mode=='RGB' and list(image.size)==case['expected_dimensions'];frames[case['image_id']]=image.copy()
    frame=frames[case['image_id']];fp=frame.load();x0,y0,x1,y1=case['geometry']['source_bbox'];W,H=case['expected_dimensions'];expected=[math.floor(x0),math.floor(H-y1),math.ceil(x1),math.ceil(H-y0)];assert expected==row['core_box'];core_receipt=row['core'];assert sha(core_receipt['path'])==core_receipt['file_SHA256']
    with Image.open(core_receipt['path']) as image:
        image.load();assert image.mode=='RGB';w,h=image.size;assert (w,h)==(expected[2]-expected[0],expected[3]-expected[1]);ip=image.load();values=[]
        for y in range(h):
            line=[]
            for x in range(w):
                r,g,b=ip[x,y];assert (r,g,b)==fp[x+expected[0],y+expected[1]];line.append(77*r+150*g+29*b);pixels_checked+=1
            values.append(line)
    plane=np.load(row['luma_path'],allow_pickle=False);assert plane.shape==(h,w) and plane.tolist()==values and hashlib.sha256(plane.astype('<u2').tobytes()).hexdigest()==row['luma_decoded_uint16_SHA256'];boxes={'U':[math.floor(w/4),0,math.ceil(3*w/4),math.ceil(9*h/20)],'L':[0,math.floor(3*h/5),math.ceil(7*w/20),h],'R':[math.floor(13*w/20),math.floor(3*h/5),w,h]}
    for name,box in boxes.items():
        minimum,yy,xx=min((values[y][x],y,x) for y in range(box[1],box[3]) for x in range(box[0],box[2]));assert row['seeds'][name]['point']==[xx,yy] and row['seeds'][name]['cost']==minimum and row['seeds'][name]['selection_box']==box
    def reachable(start,end,threshold,c):
        if values[start[1]][start[0]]>threshold or values[end[1]][end[0]]>threshold:return False
        queue=deque([tuple(start)]);seen={tuple(start)}
        while queue:
            x,y=queue.popleft()
            if (x,y)==tuple(end):return True
            for yy in range(max(0,y-1),min(h,y+2)):
                for xx in range(max(0,x-1),min(w,x+2)):
                    if (xx,yy)==(x,y) or (c==4 and abs(xx-x)+abs(yy-y)!=1) or (xx,yy) in seen or values[yy][xx]>threshold:continue
                    seen.add((xx,yy));queue.append((xx,yy))
        return False
    for c in [4,8]:
        for name,left,right in [('UL','U','L'),('LR','L','R')]:
            record=row['paths'][str(c)][name];path=record['path'];start=row['seeds'][left]['point'];end=row['seeds'][right]['point'];assert path[0]==start and path[-1]==end and len(set(map(tuple,path)))==len(path) and len(path)<=w*h
            for x,y in path:assert 0<=x<w and 0<=y<h
            for (x0,y0),(x1,y1) in zip(path,path[1:]):assert max(abs(x1-x0),abs(y1-y0))==1 and (c==8 or abs(x1-x0)+abs(y1-y0)==1)
            threshold=record['bottleneck'];assert max(values[y][x] for x,y in path)==threshold and reachable(start,end,threshold,c) and not reachable(start,end,threshold-1,c);paths_checked+=1
        delta=(row['paths'][str(c)]['UL']['bottleneck']-row['paths'][str(c)]['LR']['bottleneck'])/256;assert delta==row['deltas_gray'][str(c)]
by_id={r['annotation_id']:r for r in saved['rows']}
for sheet in saved['sheets']:
    assert sha(sheet['image']['path'])==sheet['image']['file_SHA256']
    with Image.open(sheet['image']['path']) as image:
        image.load();ip=image.load()
        for place in sheet['placements']:
            row=by_id[place['annotation_id']];box=place['raw_display_box']
            with Image.open(row['core']['path']) as core:
                core.load();cp=core.load();assert box[2]-box[0]==4*core.width and box[3]-box[1]==4*core.height
                for y in range(4*core.height):
                    for x in range(4*core.width):assert ip[box[0]+x,box[1]+y]==cp[x//4,y//4];pixels_checked+=1
obs=load('data/metadata/E554_seed_role_observations.json');assert obs['manual_views']==2 and len(obs['rows'])==8 and [r['annotation_id'] for r in obs['rows']]==[r['annotation_id'] for r in saved['rows']];assert paths_checked==32
for image in frames.values():image.close()
dump(Path('results/E554/v1/independent_crop_seed_path_audit.json'),dict(status='pass',source_crop_luma_and_raw_display_pixels_checked=pixels_checked,minimal_paths_checked=paths_checked,geometry_rederived_from_source_bbox=True,production_crop_seed_path_or_renderer_imported=False,independent_threshold_reachability=True,shared_Pillow_codec_disclosed=True,human_seed_role_judgments_not_independently_validated=True))
