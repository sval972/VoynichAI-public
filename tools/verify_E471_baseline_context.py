from pathlib import Path
from fractions import Fraction as F
import sys, json, math
sys.path.insert(0, str(Path.cwd()))
import numpy as np
from PIL import Image, ImageDraw
from tools.run_positional_inventory import load, dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings, check_guard

p = load('data/metadata/E471_preregistration.json')
f = load('data/metadata/E471_pre_view_outputs_binding_v1.json')
verify_bindings(p['bindings'])
verify_bindings(f['bindings'])
check_guard('E471_BASELINE_PREPARATION')
o = Path('results/E471/v1')
assert not (o/'independent_baseline_display_audit.json').exists()

def matrix(rows):
    return [[F(v) for v in row] for row in rows] + [[F(0), F(0), F(1)]]

def multiply(a, b):
    return [[sum((a[i][k]*b[k][j] for k in range(3)), F(0))
             for j in range(3)] for i in range(3)]

def transform(m, q):
    return [m[i][0]*F(q[0])+m[i][1]*F(q[1])+m[i][2] for i in range(2)]

def envelope(points):
    return [math.floor(min(q[0] for q in points)),
            math.floor(min(q[1] for q in points)),
            math.ceil(max(q[0] for q in points)),
            math.ceil(max(q[1] for q in points))]

maps = [matrix(json.loads(Path(v).read_text(encoding='utf8'), parse_float=str)
               ['original_source_to_target_affine_matrix']) for v in p['matrix_paths']]
center = multiply(multiply(maps[2], maps[1]), maps[0])
edge = multiply(multiply(matrix([[1,0,'1/2'],[0,1,'1/2']]), center),
                matrix([[1,0,'-1/2'],[0,1,'-1/2']]))
g = next(v for v in load('results/E438/v1/mapped_records.json') if v['id'] == 1)
v = next(v for v in load('results/E470/v1/linked_gallow_word_vectors.json') if v['id'] == 1)
assert g['source_index'] == v['gallow_source_index'] == 0
points = [[F(x) for x in row] for row in g['source_vertices_fraction']]
flat = [F(x) for x in v['matched_endpoints_fraction']]
baseline = [flat[:2], flat[2:]]
union = points + baseline
bounds = [min(q[0] for q in union)-39, min(q[1] for q in union)-39,
          max(q[0] for q in union)+39, max(q[1] for q in union)+39]
rb = [math.floor(bounds[0]), math.floor(bounds[1]),
      math.ceil(bounds[2]), math.ceil(bounds[3])]
l,t,r,bt = rb
corners = [transform(edge, q) for q in [(l,t),(r,t),(r,bt),(l,bt)]]
ib = envelope(corners)
tp = [transform(edge,q) for q in points]
tb = [transform(edge,q) for q in baseline]
plan = p['plan']
assert plan['reference_bounds_fraction'] == list(map(str,bounds))
assert plan['reference_box'] == rb
assert plan['institutional_plan']['unclipped_integer_box'] == ib
assert plan['center_matrix_fraction'] == [[str(x) for x in row] for row in center[:2]]
assert plan['source_baseline_fraction'] == [[str(x) for x in row] for row in baseline]
assert plan['target_vertices_fraction'] == [[str(x) for x in row] for row in tp]
assert plan['target_baseline_fraction'] == [[str(x) for x in row] for row in tb]
permitted = 0 <= l < r <= 3600 and 0 <= t < bt <= 3551
x0,y0,x1,y1 = ib
permitted = permitted and 0 <= x0 < x1 <= 7925 and 0 <= y0 < y1 <= 7268
b = load(o/'display_binding.json')
assert permitted == plan['all_views_permitted'] == b['all_views_permitted']
checks = 0
if permitted:
    d = b['display']
    assert d['box'] == ib
    with Image.open(p['reference_path']) as im:
        im.load()
        assert im.mode == 'RGB' and im.size == (3600,3551)
        reference = np.asarray(im)[t:bt,l:r].copy()
    with Image.open(d['reference_crop']) as im:
        assert im.mode == 'RGB' and np.array_equal(np.asarray(im),reference)
    with Image.open(p['institutional_path']) as im:
        im.load()
        assert im.mode == 'RGB' and im.size == (7925,7268)
        institutional = np.asarray(im)[y0:y1,x0:x1].copy()
    with Image.open(d['original_crop']) as im:
        assert im.mode == 'RGB' and np.array_equal(np.asarray(im),institutional)
    h,w = institutional.shape[:2]
    rep = np.empty((3*h,3*w,3),dtype=np.uint8)
    for dy in range(3):
        for dx in range(3):
            rep[dy::3,dx::3] = institutional
    def display(qs):
        return [[math.floor((x-origin)*3+F(1,2)) for x,origin in zip(q,[x0,y0])]
                for q in qs]
    dp, dl = display(tp), display(tb)
    assert d['closed_outline_vertices'] == dp+[dp[0]]
    assert d['baseline_display_points'] == dl
    right = Image.fromarray(rep.copy())
    draw = ImageDraw.Draw(right)
    draw.line([tuple(q) for q in dp+[dp[0]]],fill=(255,0,255),width=2)
    draw.line([tuple(q) for q in dl],fill=(0,200,255),width=2)
    for (x,y),color in zip(dl,[(0,160,0),(0,0,255)]):
        draw.ellipse([x-3,y-3,x+3,y+3],fill=color)
    expected = np.empty((3*h,6*w,3),dtype=np.uint8)
    expected[:,:3*w] = rep
    expected[:,3*w:] = np.asarray(right)
    assert d['diagnostic_size'] == [6*w,3*h]
    with Image.open(d['diagnostic']) as im:
        assert im.mode == 'RGB' and np.array_equal(np.asarray(im),expected)
    checks = reference.size + institutional.size + expected.size
assert 'Ran 33 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8')
assert load('data/metadata/folio_split.json')['f85_f86']['split'] == 'train'
verify_bindings(f['bindings'])
dump(o/'independent_baseline_display_audit.json',
     dict(status='pass',all_views_permitted=permitted,
          scalar_pixel_memberships_checked=checks,manual_views_so_far=0,
          independent_exact_chain_envelopes_coordinates_and_pixel_repeats=True,
          shared_Pillow_decoder_and_overlay_renderer=True,
          physical_direction_and_word_bounds_not_verified=True))
print(load(o/'independent_baseline_display_audit.json'))
