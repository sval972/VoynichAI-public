from pathlib import Path
from fractions import Fraction as F
import sys,json,math
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image,ImageDraw
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E462_preregistration.json');f=load('data/metadata/E462_pre_view_outputs_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E462_PAIRED_PREPARATION');o=Path('results/E462/v1');assert not (o/'independent_paired_display_audit.json').exists()
def full(rows):return [[F(v) for v in r] for r in rows]+[[F(0),F(0),F(1)]]
def product(a,b):return [[sum((a[i][k]*b[k][j] for k in range(3)),F(0)) for j in range(3)] for i in range(3)]
def point(m,q):return [sum((m[i][j]*F(q[j]) for j in range(2)),m[i][2]) for i in range(2)]
def integerbox(points):return [math.floor(min(q[0] for q in points)),math.floor(min(q[1] for q in points)),math.ceil(max(q[0] for q in points)),math.ceil(max(q[1] for q in points))]
matrices=[full(json.loads(Path(v).read_text(encoding='utf8'),parse_float=str)['original_source_to_target_affine_matrix']) for v in p['matrix_paths']];center=product(product(matrices[2],matrices[1]),matrices[0]);edge=product(product(full([[1,0,'1/2'],[0,1,'1/2']]),center),full([[1,0,'-1/2'],[0,1,'-1/2']]));assert p['center_matrix_fraction']==[[str(v) for v in row] for row in center[:2]];raw=sorted(load('results/E438/v1/mapped_records.json'),key=lambda r:r['id']);b=load(o/'display_binding.json');assert p['all_contexts_permitted']==b['all_views_permitted'];assert len(raw)==len(p['contexts'])==19;panels={};maxpixelchecks=0
if b['all_views_permitted']:
    with Image.open(p['reference_path']) as im:assert im.mode=='RGB' and im.size==(3600,3551);reference=np.asarray(im).copy()
    with Image.open(p['institutional_path']) as im:assert im.mode=='RGB' and im.size==(7925,7268);institution=np.asarray(im).copy()
    assert len(b['context_displays'])==19
    for r,plan,display in zip(raw,p['contexts'],b['context_displays']):
        assert r['id']==plan['id']==display['id'] and r['source_index']==plan['source_index'];a,top,c,bottom=map(F,r['raw_envelope_fraction']);box=[math.floor(a-39),math.floor(top-39),math.ceil(c+39),math.ceil(bottom+39)];assert box==plan['reference_box'];x0,y0,x1,y1=box;corners=[point(edge,q) for q in [[x0,y0],[x1,y0],[x1,y1],[x0,y1]]];ib=integerbox(corners);assert ib==plan['institutional_plan']['unclipped_integer_box'];vertices=[point(edge,q) for q in r['source_vertices_fraction']];assert plan['institutional_vertices_fraction']==[[str(v) for v in pt] for pt in vertices];l,t,right,bt=ib;assert 0<=l<right<=7925 and 0<=t<bt<=7268 and 0<=x0<x1<=3600 and 0<=y0<y1<=3551
        with Image.open(display['reference_crop']) as im:rc=np.asarray(im).copy();assert im.mode=='RGB' and np.array_equal(rc,reference[y0:y1,x0:x1])
        with Image.open(display['institutional_crop']) as im:ic=np.asarray(im).copy();assert im.mode=='RGB' and np.array_equal(ic,institution[t:bt,l:right])
        h,w=ic.shape[:2];rep=np.empty((h*2,w*2,3),dtype=np.uint8)
        for dy in [0,1]:
            for dx in [0,1]:rep[dy::2,dx::2]=ic
        dp=[[math.floor((v-origin)*2+F(1,2)) for v,origin in zip(pt,[l,t])] for pt in vertices];assert display['closed_display_vertices']==dp+[dp[0]];overlay=Image.fromarray(rep.copy());ImageDraw.Draw(overlay).line([tuple(q) for q in dp+[dp[0]]],fill=(255,0,255),width=2);expected=np.asarray(overlay)
        with Image.open(display['outline_diagnostic']) as im:assert im.mode=='RGB' and np.array_equal(np.asarray(im),expected)
        panels[r['id']]=[rc,rep,expected];assert plan['panel_sizes']==[[v.shape[1],v.shape[0]] for v in panels[r['id']]];maxpixelchecks+=rc.size+ic.size+expected.size
    assert len(b['views'])==2
    for s,v in zip(p['sheets'],b['views']):
        assert s['ids']==v['ids'];selected=[panels[k] for k in s['ids']];widths=[max(row[i].shape[1] for row in selected) for i in range(3)];height=max(a.shape[0] for row in selected for a in row);stride=height+30;size=[sum(widths)+40,stride*len(selected)+10];assert s['layout']==dict(panel_widths=widths,panel_height=height,row_stride=stride,size=size) and v['size']==size;canvas=np.full((size[1],size[0],3),255,dtype=np.uint8)
        for index,row in enumerate(selected):
            y=30+index*stride;x=10
            for a,width in zip(row,widths):h,w=a.shape[:2];canvas[y:y+h,x:x+w]=a;x+=width+10
        rendered=Image.fromarray(canvas);draw=ImageDraw.Draw(rendered)
        for i,key in enumerate(s['ids']):draw.text((10,10+i*stride),'ID '+str(key),fill='black')
        with Image.open(v['path']) as im:assert im.mode=='RGB' and np.array_equal(np.asarray(im),np.asarray(rendered))
        assert sha(v['path'])==v['sha256'];maxpixelchecks+=canvas.size
assert 'Ran 32 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');assert load('data/metadata/folio_split.json')['f85_f86']['split']=='train';verify_bindings(f['bindings']);dump(o/'independent_paired_display_audit.json',dict(status='pass',contexts=19,source_and_display_scalar_pixel_memberships_checked=maxpixelchecks,all_views_permitted=b['all_views_permitted'],manual_views_so_far=0,exact_rational_chain_vertices_crops_and_repeat_pixels=True,shared_Pillow_decoder_outline_and_header_renderer=True,visual_interpretation_not_independently_audited=True,no_native_physical_units_or_language_truth=True));print(load(o/'independent_paired_display_audit.json'))
