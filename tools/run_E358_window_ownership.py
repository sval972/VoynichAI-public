from pathlib import Path
import sys,time,hashlib,unittest
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E357_ink_components import components,gray_pixel
from tools.E358_component_ownership import ownership,parent_of_local
from tests.test_E358_component_ownership import Ownership
from tools.research_checkpoint_helpers import check_guard
start=time.perf_counter();reg=load('data/metadata/E358_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
check_guard('E357_components_qualification_v1')
q=load('results/E357/qualification_v1/validation.json');assert q['status']=='pass' and q['mask_connectivity_cases']==131072
suite=unittest.defaultTestLoader.loadTestsFromTestCase(Ownership);tested=unittest.TextTestRunner().run(suite);assert tested.wasSuccessful() and tested.testsRun==reg['fixtures']
R=Path('results/E358/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=tested.testsRun,failures=len(tested.failures),errors=len(tested.errors)))
x0,y0,x1,y1=reg['band'];width,height=x1-x0,y1-y0
with Image.open(reg['source']) as im:
    with im.crop(reg['band']).convert('RGB') as band:gray=bytes(gray_pixel(p) for p in band.getdata())
summaries=[];all_links=[]
for threshold in reg['thresholds']:
    mask=bytes(p<=threshold for p in gray)
    for conn in reg['connectivities']:
        cc=components(mask,width,height,conn,reg['max_pixels'],reg['max_foreground'],reg['max_components'])
        owned=[dict(component_index=i,component=c,**ownership(c,width,height,reg['relative_edges'])) for i,c in enumerate(cc)]
        local_links=[]
        for col,cell in enumerate(reg['cells']):
            local=load(f'results/E357/v1/{cell["id"]}_t{threshold}_c{conn}.json');left=cell['box'][0]-x0;cw=cell['box'][2]-cell['box'][0]
            for i,c in enumerate(local['all_components']):
                parent=parent_of_local(c,cw,height,left,width,height,cc);owner=owned[parent]['owner']
                local_links.append(dict(cell_id=cell['id'],cell_index=col,local_component_index=i,local_area=c['area'],local_bbox=c['bbox'],local_touches_right_edge=c['bbox'][2]==cw,local_filtered=c['area']>=reg['min_area'],parent_component_index=parent,global_parent_area=cc[parent]['area'],owner_cell_id=None if owner is None else reg['cells'][owner]['id'],owner_cell_index=owner,local_source=f'results/E357/v1/{cell["id"]}_t{threshold}_c{conn}.json'))
        counts=[sum(c['component']['area']>=reg['min_area'] and c['owner']==i for c in owned) for i in range(23)]
        global_count=sum(c['component']['area']>=reg['min_area'] for c in owned);unowned=sum(c['component']['area']>=reg['min_area'] and c['owner'] is None for c in owned)
        checks={cell:dict(fragments=len(pieces:=[c for c in local_links if c['cell_id']==cell and c['local_filtered'] and c['local_touches_right_edge']]),all_owned_by_expected_neighbor=bool(pieces) and all(c['owner_cell_id']==neighbor for c in pieces)) for cell,neighbor in reg['expected_right_neighbor'].items()}
        rec=dict(threshold=threshold,connectivity=conn,band_size=[width,height],gray_sha256=hashlib.sha256(gray).hexdigest(),mask_sha256=hashlib.sha256(mask).hexdigest(),all_global_components=owned,local_parent_links=local_links,global_filtered_count=global_count,majority_owned_counts=counts,unowned_filtered_count=unowned,boundary_checks=checks)
        dump(R/f'ownership_t{threshold}_c{conn}.json',rec)
        summaries.append({k:rec[k] for k in ('threshold','connectivity','global_filtered_count','majority_owned_counts','unowned_filtered_count','boundary_checks')});all_links.extend(local_links)
    dump(R/f'checkpoint_t{threshold}.json',dict(complete_threshold=threshold,records=len(summaries),seconds=time.perf_counter()-start));assert time.perf_counter()-start<=reg['math_seconds_cap']
primary=[s for s in summaries if s['connectivity']==8]
g3=all(c['all_owned_by_expected_neighbor'] for s in primary for c in s['boundary_checks'].values());g4=all(s['global_filtered_count']==23 and s['majority_owned_counts']==[1]*23 and s['unowned_filtered_count']==0 for s in primary)
dump(R/'summary.json',summaries);dump(R/'predictions.json',dict(G1='PASS',G2='PENDING_INDEPENDENT',G3='PASS' if g3 else 'FAIL',G4='PASS' if g4 else 'FAIL',postoutcome_followup=True,E357_unchanged=True,no_intrinsic_glyph_or_reading_claim=True,seconds=time.perf_counter()-start))
print(dict(G3=g3,G4=g4,primary=[{k:s[k] for k in ('threshold','global_filtered_count','unowned_filtered_count','boundary_checks')} for s in primary],seconds=time.perf_counter()-start))
