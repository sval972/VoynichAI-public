"""Independent source-gray/row-run/background-border and coordinate reconstruction."""
from pathlib import Path
import sys,json,hashlib,time
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.E364_independent_holes import direct_holes
from tools.E357_independent_run_components import row_run_components,scalar_gray
from tools.research_checkpoint_helpers import check_guard
root=Path.cwd();start=time.perf_counter()
def read(p):return json.loads((root/p).read_text(encoding='utf-8-sig'))
def sha(p):
    with (root/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/E365_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
for t in ('E364_holes_qualification_v1','E365_known_source_holes_v1'):check_guard(t)
assert read('results/E365/v1/fixtures.json')==dict(tests=6,failures=0,errors=0)
summ=[];ncomponents=nholes=word_memberships=0
for d in reg['printed_records']:
    src=read(d['source']);out=[];w,h=reg['printed_band_size']
    for c in src['all_global_components']:
        cc=c['component'];x0,y0,x1,y1=cc['bbox'];cw,ch=x1-x0,y1-y0;ps=set(cc['pixels']);mask=bytes((y+y0)*w+x+x0 in ps for y in range(ch) for x in range(cw));loop=[]
        for hole in direct_holes(mask,cw,ch,d['connectivity']):
            converted=[]
            for p in hole['pixels']:
                yy,xx=divmod(p,cw);converted.append((yy+y0)*w+xx+x0)
            b=hole['bbox'];loop.append(dict(area=hole['area'],bbox=[x0+b[0],y0+b[1],x0+b[2],y0+b[3]],pixels=sorted(converted)))
        out.append(dict(component_index=c['component_index'],source_component=cc,owner=c['owner'],area_retained=cc['area']>=12,isolated_component_measurement=True,holes=loop,hole_count=len(loop)));ncomponents+=1;nholes+=len(loop)
    lists=[[r['hole_count'] for r in out if r['area_retained'] and r['owner']==i] for i in range(23)]
    record=dict(descriptor=d,source_sha256=sha(d['source']),components=out,retained_owner_component_hole_counts=lists,all_component_count=len(out),all_isolated_component_hole_count=sum(r['hole_count'] for r in out));assert record==read(f'results/E365/v1/printed_t{d["threshold"]}_c{d["connectivity"]}.json')
    summ.append(dict(role='printed',threshold=d['threshold'],connectivity=d['connectivity'],retained_owner_component_hole_counts=lists,all_component_count=len(out),all_isolated_component_hole_count=record['all_isolated_component_hole_count']))
x0,y0,x1,y1=reg['word_box'];w,h=x1-x0,y1-y0
with Image.open(root/reg['word_source']) as image:
    size=list(image.size)
    with image.crop(reg['word_box']).convert('RGB') as crop:gray=bytes(scalar_gray(p) for p in crop.getdata())
for threshold in reg['thresholds']:
    mask=bytes(1 if v<=threshold else 0 for v in gray)
    for conn in reg['connectivities']:
        cc=row_run_components(mask,w,h,conn);small=[i for i,c in enumerate(cc) if c['area']<12];foreground=set()
        for c in cc:
            if c['area']>=12:foreground.update(c['pixels'])
        retained=bytes(1 if i in foreground else 0 for i in range(w*h));modes=[]
        for name,m in [('ALL_INK',mask),('AREA12',retained)]:
            loop=direct_holes(m,w,h,conn);modes.append(dict(kind=name,foreground_pixels=[i for i,v in enumerate(m) if v],mask_sha256=hashlib.sha256(m).hexdigest(),holes=loop,hole_count=len(loop)));nholes+=len(loop);word_memberships+=sum(hole['area'] for hole in loop)
        record=dict(source=reg['word_source'],source_sha256=sha(reg['word_source']),source_size=size,word_box=reg['word_box'],word_size=[w,h],threshold=threshold,connectivity=conn,gray_sha256=hashlib.sha256(gray).hexdigest(),all_foreground_components=cc,excluded_small_component_indices=small,mask_modes=modes,approximate_box_not_certified_partition=True);assert record==read(f'results/E365/v1/word_t{threshold}_c{conn}.json')
        summ.append(dict(role='word',threshold=threshold,connectivity=conn,all_foreground_components=len(cc),excluded_small_components=len(small),hole_counts={m['kind']:m['hole_count'] for m in modes}))
    assert time.perf_counter()-start<=300
assert summ==read('results/E365/v1/summary.json') and len(summ)==12
primary=[s for s in summ if s['connectivity']==8];printed=[s for s in primary if s['role']=='printed'];word=[s for s in primary if s['role']=='word']
g3=all(s['retained_owner_component_hole_counts'][reg['printed_labels'].index(v)]==[1] for s in printed for v in reg['vowel_labels']);g4=all(s['hole_counts']['ALL_INK']==4 for s in word);p=read('results/E365/v1/predictions.json');assert p['G1']=='PASS' and p['G2']=='PENDING_INDEPENDENT' and p['G3']==('PASS' if g3 else 'FAIL') and p['G4']==('PASS' if g4 else 'FAIL')
v=dict(status='pass',printed_components_compared=ncomponents,all_hole_entries_compared=nholes,word_hole_membership_entries_compared=word_memberships,summary_records=12,independent_direct_border_holes_and_row_runs=True,no_production_adapter_import=True,all_noise_and_settings_retained=True,source_hashes_unchanged=True,no_native_or_protected_processing=True,final_gates=dict(G1='PASS',G2='PASS',G3=p['G3'],G4=p['G4']),seconds=time.perf_counter()-start)
(root/'results/E365/v1/independent_validation.json').write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8');print(v)
