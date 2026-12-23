from pathlib import Path
import sys,time,unittest,hashlib
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E365_component_hole_records import source_holes
from tools.E364_digital_holes import holes
from tools.E357_ink_components import components,gray_pixel
from tests.test_E365_component_hole_records import Adapter
from tools.research_checkpoint_helpers import check_guard
start=time.perf_counter();reg=load('data/metadata/E365_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
check_guard('E364_holes_qualification_v1');qual=load('results/E364/qualification_v1/validation.json');assert qual['status']=='pass' and qual['mask_connectivity_cases']==131072
suite=unittest.defaultTestLoader.loadTestsFromTestCase(Adapter);tested=unittest.TextTestRunner().run(suite);assert tested.wasSuccessful() and tested.testsRun==6
R=Path('results/E365/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=6,failures=0,errors=0));summ=[]
for desc in reg['printed_records']:
    src=load(desc['source']);out=[];w,h=reg['printed_band_size']
    for c in src['all_global_components']:
        loop=source_holes(c['component'],w,h,desc['connectivity'])
        out.append(dict(component_index=c['component_index'],source_component=c['component'],owner=c['owner'],area_retained=c['component']['area']>=12,isolated_component_measurement=True,holes=loop,hole_count=len(loop)))
    lists=[[r['hole_count'] for r in out if r['area_retained'] and r['owner']==i] for i in range(23)]
    record=dict(descriptor=desc,source_sha256=sha(desc['source']),components=out,retained_owner_component_hole_counts=lists,all_component_count=len(out),all_isolated_component_hole_count=sum(r['hole_count'] for r in out))
    dump(R/f'printed_t{desc["threshold"]}_c{desc["connectivity"]}.json',record);summ.append(dict(role='printed',threshold=desc['threshold'],connectivity=desc['connectivity'],retained_owner_component_hole_counts=lists,all_component_count=len(out),all_isolated_component_hole_count=record['all_isolated_component_hole_count']))
x0,y0,x1,y1=reg['word_box'];w,h=x1-x0,y1-y0
with Image.open(reg['word_source']) as image:
    size=list(image.size)
    with image.crop(reg['word_box']).convert('RGB') as crop:gray=bytes(gray_pixel(p) for p in crop.getdata())
for threshold in reg['thresholds']:
    mask=bytes(v<=threshold for v in gray)
    for conn in reg['connectivities']:
        cc=components(mask,w,h,conn);small=[i for i,c in enumerate(cc) if c['area']<12];fg={p for c in cc if c['area']>=12 for p in c['pixels']};retained=bytes(i in fg for i in range(w*h))
        modes=[]
        for name,m in [('ALL_INK',mask),('AREA12',retained)]:
            loop=holes(m,w,h,conn);modes.append(dict(kind=name,foreground_pixels=[i for i,v in enumerate(m) if v],mask_sha256=hashlib.sha256(m).hexdigest(),holes=loop,hole_count=len(loop)))
        record=dict(source=reg['word_source'],source_sha256=sha(reg['word_source']),source_size=size,word_box=reg['word_box'],word_size=[w,h],threshold=threshold,connectivity=conn,gray_sha256=hashlib.sha256(gray).hexdigest(),all_foreground_components=cc,excluded_small_component_indices=small,mask_modes=modes,approximate_box_not_certified_partition=True)
        dump(R/f'word_t{threshold}_c{conn}.json',record);summ.append(dict(role='word',threshold=threshold,connectivity=conn,all_foreground_components=len(cc),excluded_small_components=len(small),hole_counts={m['kind']:m['hole_count'] for m in modes}))
    dump(R/f'checkpoint_word_t{threshold}.json',dict(records=len(summ),seconds=time.perf_counter()-start));assert time.perf_counter()-start<=300
primary=[s for s in summ if s['connectivity']==8];printed=[s for s in primary if s['role']=='printed'];word=[s for s in primary if s['role']=='word']
g3=all(s['retained_owner_component_hole_counts'][reg['printed_labels'].index(v)]==[1] for s in printed for v in reg['vowel_labels']);g4=all(s['hole_counts']['ALL_INK']==4 for s in word)
pred=dict(G1='PASS',G2='PENDING_INDEPENDENT',G3='PASS' if g3 else 'FAIL',G4='PASS' if g4 else 'FAIL',no_letter_count_or_reading_truth=True,seconds=time.perf_counter()-start)
dump(R/'summary.json',summ);dump(R/'predictions.json',pred);print(dict(predictions=pred,word_counts=[{k:s[k] for k in ('threshold','hole_counts')} for s in word]))
