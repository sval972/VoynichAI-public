from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image,ImageDraw
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E439_display_coordinates import display_points,repeat_rgb
from tools.E462_sheet_layout import sheet
p=load('data/metadata/E462_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E462/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E456_exact_frame_chain','tests.test_E443_fixed_projection','tests.test_E439_display_coordinates','tests.test_annotation_geometry','tests.test_E462_sheet_layout'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 32 tests' in q.stderr;displays=[];panels={}
if p['all_contexts_permitted']:
    with Image.open(p['reference_path']) as im:im.load();assert im.mode=='RGB' and im.size==(3600,3551);reference=im.copy()
    with Image.open(p['institutional_path']) as im:im.load();assert im.mode=='RGB' and im.size==(7925,7268);institution=im.copy()
    for r in p['contexts']:
        folder=o/('id'+str(r['id']));folder.mkdir();box=r['institutional_plan']['unclipped_integer_box'];rc=reference.crop(r['reference_box']);ic=institution.crop(box);rp=folder/'reference_original_context.png';ip=folder/'institutional_original_context.png';rc.save(rp);ic.save(ip);repeat=repeat_rgb(np.asarray(ic),2);points=display_points(r['institutional_vertices_fraction'],box,2);overlay=Image.fromarray(repeat.copy());ImageDraw.Draw(overlay).line(points+[points[0]],fill=(255,0,255),width=2);op=folder/'institutional_outline_diagnostic.png';overlay.save(op);panels[r['id']]=[np.asarray(rc),repeat,np.asarray(overlay)];displays.append(dict(id=r['id'],reference_crop=rp.as_posix(),institutional_crop=ip.as_posix(),outline_diagnostic=op.as_posix(),closed_display_vertices=[list(v) for v in points]+[list(points[0])]))
    views=[]
    for i,s in enumerate(p['sheets']):
        path=o/('paired_shapes_'+str(i+1)+'.png');image=sheet(s['ids'],[panels[v] for v in s['ids']],s['layout']);image.save(path);views.append(dict(path=path.as_posix(),sha256=sha(path),size=list(image.size),ids=s['ids']))
else:views=[]
dump(o/'display_binding.json',dict(all_views_permitted=p['all_contexts_permitted'],context_displays=displays,views=views,manual_views_so_far=0));dump(o/'summary.json',dict(status='pass_preparation',all_views_permitted=p['all_contexts_permitted'],contexts=len(p['contexts']),manual_views=0,body_seconds=time.monotonic()-start,physical_unit_truth=False,E456_primary_refusal_preserved=True));print(load(o/'summary.json'));print(views)
