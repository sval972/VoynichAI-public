"""Independent row-run and set-intersection audit; no production ownership imports."""
from pathlib import Path
import sys,json,hashlib,time
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.E357_independent_run_components import row_run_components,scalar_gray
from tools.research_checkpoint_helpers import check_guard
root=Path.cwd();start=time.perf_counter()
def read(p):return json.loads((root/p).read_text(encoding='utf-8-sig'))
def digest(p):
    with (root/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/E358_preregistration.json')
for p,h in reg['bindings'].items():assert digest(p)==h,p
for tag in ('E357_components_qualification_v1','E358_window_ownership_v1'):check_guard(tag)
q=read('results/E357/qualification_v1/validation.json');assert q['status']=='pass' and q['mask_connectivity_cases']==131072
fx=read('results/E358/v1/fixtures.json');assert fx==dict(tests=8,failures=0,errors=0)
old=read('data/metadata/E357_preregistration.json');assert reg['cells']==old['windows'][:23]
assert reg['band']==[373,1155,1622,1243] and reg['thresholds']==[100,130,160] and set(reg['connectivities'])=={4,8} and reg['min_area']==12
x0,y0,x1,y1=reg['band'];width,height=x1-x0,y1-y0
edges=reg['relative_edges'];assert len(edges)==24 and edges[0]==0 and edges[-1]==width
for i,c in enumerate(reg['cells']):assert c['box']==[edges[i]+x0,y0,edges[i+1]+x0,y1]
cell_sets=[{y*width+x for y in range(height) for x in range(a,b)} for a,b in zip(edges,edges[1:])]
assert sum(map(len,cell_sets))==width*height
with Image.open(root/reg['source']) as image:
    with image.crop(reg['band']).convert('RGB') as band:gray=bytes(scalar_gray(p) for p in band.getdata())
summaries=[];components_checked=links_checked=pixels_checked=0
for threshold in reg['thresholds']:
    mask=bytearray(1 if v<=threshold else 0 for v in gray)
    for conn in reg['connectivities']:
        cc=row_run_components(mask,width,height,conn)
        sets=[set(c['pixels']) for c in cc]
        assert sorted(p for c in cc for p in c['pixels'])==[i for i,v in enumerate(mask) if v]
        owned=[]
        for i,(c,s) in enumerate(zip(cc,sets)):
            counts=[len(s.intersection(cell)) for cell in cell_sets];assert sum(counts)==c['area']
            winning=[j for j,n in enumerate(counts) if n>len(s)/2]
            owned.append(dict(component_index=i,component=c,counts=counts,owner=winning[0] if winning else None,crosses_cell_boundary=len([n for n in counts if n])>1))
        links=[]
        for col,cell in enumerate(reg['cells']):
            path=f'results/E357/v1/{cell["id"]}_t{threshold}_c{conn}.json';local=read(path);cw=cell['box'][2]-cell['box'][0]
            for i,c in enumerate(local['all_components']):
                lifted=set()
                for p in c['pixels']:
                    yy,xx=divmod(p,cw);lifted.add(yy*width+xx+edges[col])
                parents=[j for j,s in enumerate(sets) if len(s.intersection(lifted))==len(lifted)];assert len(parents)==1
                parent=parents[0];owner=owned[parent]['owner']
                links.append(dict(cell_id=cell['id'],cell_index=col,local_component_index=i,local_area=c['area'],local_bbox=c['bbox'],local_touches_right_edge=c['bbox'][2]==cw,local_filtered=c['area']>=12,parent_component_index=parent,global_parent_area=cc[parent]['area'],owner_cell_id=None if owner is None else reg['cells'][owner]['id'],owner_cell_index=owner,local_source=path))
        kept=[c for c in owned if c['component']['area']>=12];counts=[sum(c['owner']==i for c in kept) for i in range(23)]
        checks={}
        for cell,neighbor in reg['expected_right_neighbor'].items():
            pieces=[l for l in links if l['cell_id']==cell and l['local_filtered'] and l['local_touches_right_edge']]
            checks[cell]=dict(fragments=len(pieces),all_owned_by_expected_neighbor=bool(pieces) and all(l['owner_cell_id']==neighbor for l in pieces))
        rec=dict(threshold=threshold,connectivity=conn,band_size=[width,height],gray_sha256=hashlib.sha256(gray).hexdigest(),mask_sha256=hashlib.sha256(mask).hexdigest(),all_global_components=owned,local_parent_links=links,global_filtered_count=len(kept),majority_owned_counts=counts,unowned_filtered_count=sum(c['owner'] is None for c in kept),boundary_checks=checks)
        assert rec==read(f'results/E358/v1/ownership_t{threshold}_c{conn}.json')
        summaries.append({k:rec[k] for k in ('threshold','connectivity','global_filtered_count','majority_owned_counts','unowned_filtered_count','boundary_checks')})
        components_checked+=len(cc);links_checked+=len(links);pixels_checked+=sum(map(len,sets))
    assert time.perf_counter()-start<=reg['math_seconds_cap']
assert summaries==read('results/E358/v1/summary.json')
primary=[s for s in summaries if s['connectivity']==8]
g3=all(c['all_owned_by_expected_neighbor'] for s in primary for c in s['boundary_checks'].values())
g4=all(s['global_filtered_count']==23 and s['majority_owned_counts']==[1]*23 and s['unowned_filtered_count']==0 for s in primary)
pred=read('results/E358/v1/predictions.json');assert pred['G1']=='PASS' and pred['G2']=='PENDING_INDEPENDENT' and pred['G3']==('PASS' if g3 else 'FAIL') and pred['G4']==('PASS' if g4 else 'FAIL')
out=dict(status='pass',registration_sha256=digest('data/metadata/E358_preregistration.json'),configurations=6,components_compared=components_checked,local_parent_links_compared=links_checked,foreground_membership_entries_compared=pixels_checked,independent_set_intersections_and_row_runs=True,no_production_ownership_import=True,all_noise_and_unowned_retained=True,E357_unchanged=True,final_gates=dict(G1='PASS',G2='PASS',G3=pred['G3'],G4=pred['G4']),seconds=time.perf_counter()-start)
(root/'results/E358/v1/independent_validation.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(out)
