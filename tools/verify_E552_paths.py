from pathlib import Path
from collections import deque
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E552_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E552_native_output_binding.json')['bindings']);verify_bindings(load('data/metadata/E552_observation_freeze.json')['bindings']);saved=load('results/E552/v1/native_paths.json');checked=0
for source,row in zip(p['sources'],saved['rows']):
    assert source['annotation_id']==row['annotation_id'] and sha(source['path'])==source['source_SHA256']
    with Image.open(source['path']) as image:
        image.load();pixels=image.load();w,h=image.size;values=[]
        for y in range(h):
            line=[]
            for x in range(w):r,g,b=pixels[x,y];line.append(77*r+150*g+29*b);checked+=1
            values.append(line)
    cost=np.load(row['luma_path'],allow_pickle=False);assert cost.shape==(h,w) and cost.tolist()==values and hashlib.sha256(cost.astype('<u2').tobytes()).hexdigest()==row['luma_decoded_uint16_SHA256'];boxes={'U':[w//4,0,-(-3*w//4),-(-9*h//20)],'L':[0,3*h//5,-(-7*w//20),h],'R':[13*w//20,3*h//5,w,h]}
    for name,box in boxes.items():
        candidates=[(values[y][x],y,x) for y in range(box[1],box[3]) for x in range(box[0],box[2])];minimum,y,x=min(candidates);assert row['seeds'][name]['point']==[x,y] and row['seeds'][name]['cost']==minimum and row['seeds'][name]['selection_box']==box
    def reachable(start,end,threshold,c):
        if values[start[1]][start[0]]>threshold or values[end[1]][end[0]]>threshold:return False
        visited={tuple(start)};queue=deque([tuple(start)])
        while queue:
            x,y=queue.popleft()
            if (x,y)==tuple(end):return True
            for yy in range(max(0,y-1),min(h,y+2)):
                for xx in range(max(0,x-1),min(w,x+2)):
                    if (xx,yy)==(x,y) or (c==4 and abs(xx-x)+abs(yy-y)!=1) or (xx,yy) in visited or values[yy][xx]>threshold:continue
                    visited.add((xx,yy));queue.append((xx,yy))
        return False
    for c in [4,8]:
        for name,left,right in [('UL','U','L'),('LR','L','R')]:
            r=row['paths'][str(c)][name];start=row['seeds'][left]['point'];end=row['seeds'][right]['point'];path=r['path'];assert path[0]==start and path[-1]==end and len(path)<=w*h and len(set(map(tuple,path)))==len(path);assert all(0<=x<w and 0<=y<h for x,y in path)
            for (x0,y0),(x1,y1) in zip(path,path[1:]):assert max(abs(x1-x0),abs(y1-y0))==1 and (c==8 or abs(x1-x0)+abs(y1-y0)==1)
            threshold=r['bottleneck'];assert max(values[y][x] for x,y in path)==threshold and reachable(start,end,threshold,c) and not reachable(start,end,threshold-1,c)
        expected=(row['paths'][str(c)]['UL']['bottleneck']-row['paths'][str(c)]['LR']['bottleneck'])/256;assert expected==row['deltas_gray'][str(c)]
display=saved['display'];assert sha(display['image']['path'])==display['image']['file_SHA256']
with Image.open(display['image']['path']) as sheet:
    sheet.load();sp=sheet.load()
    for source,place in zip(p['sources'],display['placements']):
        assert source['annotation_id']==place['annotation_id'];box=place['raw_display_box']
        with Image.open(source['path']) as core:
            core.load();cp=core.load();assert box[2]-box[0]==4*core.width and box[3]-box[1]==4*core.height
            for y in range(box[3]-box[1]):
                for x in range(box[2]-box[0]):assert sp[box[0]+x,box[1]+y]==cp[x//4,y//4];checked+=1
obs=load('data/metadata/E552_seed_role_observations.json');assert obs['manual_views']==1 and len(obs['rows'])==3;dump(Path('results/E552/v1/independent_luma_seed_path_audit.json'),dict(status='pass',source_and_raw_display_pixels_checked=checked,minimal_paths_checked=12,independent_threshold_reachability_not_production_Dijkstra=True,all_seed_and_luma_values_replayed=True,shared_Pillow_PNG_codec_disclosed=True,human_seed_role_judgments_not_independently_validated=True))
