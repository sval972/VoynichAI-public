from pathlib import Path
import sys,json,hashlib,time
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.E357_independent_run_components import row_run_components,scalar_gray
from tools.research_checkpoint_helpers import check_guard
start=time.perf_counter();root=Path.cwd();R=root/'results/E357/v1'
def read(path):return json.loads((root/path).read_text(encoding='utf-8-sig'))
def digest(path):
    with (root/path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/E357_preregistration.json')
for p,h in reg['bindings'].items():assert digest(p)==h,p
check_guard('E357_components_qualification_v1');check_guard('E357_historical_components_v1')
q=read('results/E357/qualification_v1/validation.json');assert q['status']=='pass' and q['mask_connectivity_cases']==131072 and q['scientific_fixtures']==10 and q['registration_sha256']==digest('data/metadata/E357_preregistration.json')
declared=reg['windows'];assert len(declared)==32 and len({w['id'] for w in declared})==32
key=read('data/metadata/LR038_original_alphabet_observations_v1.json');cs=[p['centre_x'] for p in key['geometry_inventory_analytic_not_fitted_decoder']];edges=[373]+[(cs[i]+cs[i+1])//2 for i in range(22)]+[1622]
for i,w in enumerate(declared[:23]):assert w['id']=='key_'+key['printed_labels_left_to_right'][i] and w['box']==[edges[i],1155,edges[i+1],1243] and w['reference_length']==1
ink=read('data/metadata/E354_keyed_physical_observations_v1.json')['groups'];ref=read('data/metadata/E355_reference_observations_v2.json')['words']
for w,g,r in zip(declared[23:30],ink,ref):
    assert w['box']==g['raw_box'] and w['id']=='ink_'+str(g['position'])
    expected_length=len(r['source_candidates'][0]) if r['literal_certified'] else None
    assert w['reference_length']==expected_length
assert declared[30]['box']==[1660,1155,1740,1243] and declared[31]['box']==[1300,1290,1380,1378]
rows=[];total_components=0;total_foreground=0
for source in sorted({w['source'] for w in declared}):
    with Image.open(root/source) as full:
        for w in [w for w in declared if w['source']==source]:
            x0,y0,x1,y1=w['box'];width,height=x1-x0,y1-y0
            region=full.crop(w['box']).convert('RGB');gbytes=bytes(scalar_gray(p) for p in region.getdata());region.close()
            for threshold in reg['thresholds']:
                mask=bytearray(1 if gray<=threshold else 0 for gray in gbytes)
                for conn in reg['connectivities']:
                    found=row_run_components(mask,width,height,conn);actual=read(f'results/E357/v1/{w["id"]}_t{threshold}_c{conn}.json')
                    assert actual['window']==w and actual['threshold']==threshold and actual['connectivity']==conn
                    assert actual['gray_sha256']==hashlib.sha256(gbytes).hexdigest() and actual['mask_sha256']==hashlib.sha256(mask).hexdigest()
                    assert actual['all_components']==found
                    count=len([c for c in found if c['area']>=12]);small=len([c for c in found if c['area']<12]);fg=sum(c['area'] for c in found)
                    assert fg==sum(mask) and sorted(p for c in found for p in c['pixels'])==[i for i,v in enumerate(mask) if v]
                    assert actual['all_component_count']==len(found) and actual['filtered_component_count']==count and actual['small_component_count']==small and actual['foreground_pixels']==fg
                    eq=None if w['reference_length'] is None else count==w['reference_length'];assert actual['count_matches_reference'] is eq
                    rows.append(dict(id=w['id'],role=w['role'],reference_length=w['reference_length'],threshold=threshold,connectivity=conn,all_count=len(found),filtered_count=count,small_count=small,count_matches_reference=eq));total_components+=len(found);total_foreground+=fg
            assert time.perf_counter()-start<=reg['math_seconds_cap']
assert rows==read('results/E357/v1/counts.json') and len(rows)==192
primary=[r for r in rows if r['connectivity']==8]
robust={role:[w['id'] for w in declared if w['role']==role and w['reference_length'] is not None and [r['count_matches_reference'] for r in primary if r['id']==w['id']]==[False,False,False]] for role in ('historical_ink','printed_key')}
pred=read('results/E357/v1/predictions.json');assert pred['robust_ink_mismatch_windows']==robust['historical_ink'] and pred['robust_printed_mismatch_windows']==robust['printed_key']
assert pred['G3']==('PASS' if robust['historical_ink'] else 'FAIL') and pred['G4']==('PASS' if robust['printed_key'] else 'FAIL')
out=dict(status='pass',windows=32,records=192,all_components_compared=total_components,foreground_membership_entries_compared=total_foreground,all_noise_and_unknown_reference_retained=True,independent_row_run_algorithm_and_scalar_gray=True,no_production_analysis_import=True,not_independent_physical_glyph_interpretation=True,seconds=time.perf_counter()-start,source_hashes_unchanged=True)
(R/'independent_validation.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(out)
