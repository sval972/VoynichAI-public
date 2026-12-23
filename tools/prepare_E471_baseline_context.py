from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image,ImageDraw
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E439_display_coordinates import display_points,repeat_rgb
from tools.E471_segment_display import segment
p=load('data/metadata/E471_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E471/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E471_segment_display','tests.test_E456_exact_frame_chain','tests.test_E443_fixed_projection','tests.test_E439_display_coordinates','tests.test_annotation_geometry'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 33 tests' in q.stderr;plan=p['plan'];display=None
if plan['all_views_permitted']:
    with Image.open(p['reference_path']) as im:im.load();assert im.mode=='RGB' and im.size==(3600,3551);rc=im.crop(plan['reference_box']);rc.save(o/'reference_original_context.png')
    box=plan['institutional_plan']['unclipped_integer_box']
    with Image.open(p['institutional_path']) as im:im.load();assert im.mode=='RGB' and im.size==(7925,7268);crop=im.crop(box)
    cp=o/'institutional_original_context.png';crop.save(cp);repeat=repeat_rgb(np.asarray(crop),3);points=display_points(plan['target_vertices_fraction'],box,3);line=segment(plan['target_baseline_fraction'],box,3);right=Image.fromarray(repeat.copy());draw=ImageDraw.Draw(right);draw.line(points+[points[0]],fill=(255,0,255),width=2);draw.line(line,fill=(0,200,255),width=2)
    for (x,y),color in zip(line,[(0,160,0),(0,0,255)]):draw.ellipse([x-3,y-3,x+3,y+3],fill=color)
    canvas=np.concatenate([repeat,np.asarray(right)],axis=1);dp=o/'institutional_baseline_diagnostic.png';Image.fromarray(canvas).save(dp);display=dict(box=box,original_crop=cp.as_posix(),reference_crop=(o/'reference_original_context.png').as_posix(),diagnostic=dp.as_posix(),diagnostic_size=[canvas.shape[1],canvas.shape[0]],closed_outline_vertices=[list(v) for v in points]+[list(points[0])],baseline_display_points=[list(v) for v in line])
dump(o/'display_binding.json',dict(all_views_permitted=plan['all_views_permitted'],display=display,manual_views_so_far=0));dump(o/'summary.json',dict(status='pass_preparation',all_views_permitted=plan['all_views_permitted'],manual_views=0,body_seconds=time.monotonic()-start,no_text_glyph_identity_or_physical_word_truth=True));print(load(o/'summary.json'));print(display)
