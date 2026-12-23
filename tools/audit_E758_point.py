"""Independent TRAIN source/mask/union-find/rational gate reconstruction."""
from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction
from PIL import Image
import numpy as np
import hashlib,json,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.spatial_component_oracle import oracle_components
def load(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
checked={}
for name in ['E758_preregistration.json','E758_annotation_freeze.json','E758_code_freeze.json']:
    for p,h in load('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p;checked[p]=h
for p,h in load('results/E758/v1/gate_qualification.json')['bindings'].items():assert sha(p)==h,p
freeze=load('results/E758/v1/measurement_freeze.json')
for p,h in freeze['hashes'].items():assert sha(p)==h,p
# Metadata-only TRAIN checks precede all image decoding in this implementation.
split=load('data/metadata/folio_split.json');assert split['f85_f86']['split']=='train' and 'f86v5' in split['f85_f86']['pages']
mapping=load('results/E034/v1/mapping.json');p2=[m for m in mapping['mappings'] if m['slot']=='P2'];assert len(p2)==1
assert p2[0]['page']=='f86v5' and p2[0]['locus_id']=='f86v5.27'
assert p2[0]['documented_surfaces']['f86v5']['split']=='train' and p2[0]['documented_surfaces']['f86v5']['folio_group']=='f85_f86'
assert sha('data/metadata/folio_split.json')==mapping['hashes']['data/metadata/folio_split.json']
regions=load('results/E034/v1/regions.json')
c=next(v for v in regions if v['name']=='P2_context');d=next(v for v in regions if v['name']=='P2_detail')
assert c['box']==[330,2020,2180,2250] and d['box']==[1810,2075,2085,2195]
assert c['path']=='data/images/E034/P2_context.png' and d['path']=='data/images/E034/P2_detail.png'
assert sha(c['path'])==c['sha256'] and sha(d['path'])==d['sha256']
context=np.asarray(Image.open(root/c['path']));detail=np.asarray(Image.open(root/d['path']))
assert detail.shape==(120,275,3) and context.shape==(230,1850,3)
assert np.array_equal(detail,context[55:175,1480:1755])
annotation=load('results/E758/v1/annotation_observations.json');assert annotation['point_function']=='UNKNOWN'
assert sum(v['views'] for v in annotation['views'])==2 and len(annotation['views'])==2
assert annotation['reference_and_point_complete'] and annotation['new_crops_enlargement_resampling_OCR_or_extra_views']==0
assert annotation['source_origin']==[1810,2075]
for name in ['reference','point']:
    x0,y0,x1,y1=annotation[name+'_hint_detail'];assert annotation[name+'_hint_source']==[x0+1810,y0+2075,x1+1810,y1+2075]
data=load('results/E758/v1/point_measurements.json');summary=load('results/E758/v1/point_summary.json')
assert data['source']==d['path'] and data['source_sha256']==d['sha256'] and data['thresholds']==[128,64,192]
gray=np.asarray(Image.open(root/d['path']).convert('L'));assert gray.tobytes()==(root/data['L_path']).read_bytes() and sha(data['L_path'])==data['L_sha256']
max_error=0.0;total_components=0;ink_memberships=0;gates={}
def compare(a,b):
    global max_error
    if isinstance(a,float) or isinstance(b,float):
        error=abs(a-b);max_error=max(max_error,error);assert error<=1e-12,(a,b)
    elif isinstance(a,dict):
        assert set(a)==set(b)
        for k in a:compare(a[k],b[k])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):compare(x,y)
    else:assert a==b,(a,b)
def overlap(a,b):
    area=lambda r:(r[2]-r[0])*(r[3]-r[1])
    inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return Fraction(inter,area(a)+area(b)-inter)
for t in [128,64,192]:
    mask=gray<t;m=data['measurements'][str(t)]
    assert mask.astype(np.uint8).tobytes()==(root/m['mask_path']).read_bytes() and sha(m['mask_path'])==m['mask_sha256']
    found=oracle_components(mask.tolist());compare(m['components'],found);total_components+=len(found);ink_memberships+=int(np.count_nonzero(mask))
    body=min(found,key=lambda x:(-x['area'],x['bbox'][1],x['bbox'][0])) if found else None
    ids=[a['id'] for a in found if a is not body and a['area']>=4 and a['area']*5<=body['area']]
    height=body['bbox'][3]-body['bbox'][1] if body else 0
    rel=None
    if body is not None and len(ids)==1:
        dot=found[ids[0]];n=dot['area'];bx,by,ex,ey=body['bbox']
        rel=[float(Fraction(dot['centroid_twice_numerator'][0]-2*n*bx,2*n*(ex-bx))),float(Fraction(dot['centroid_twice_numerator'][1]-2*n*by,2*n*(ey-by)))]
    expected=dict(threshold=t,width=275,height=120,components=found,body_id=body['id'] if body else None,body_height=height,
                  body_height_ready=height>=20,candidate_ids=ids,relative_xy=rel,mask_path=m['mask_path'],mask_sha256=m['mask_sha256'])
    compare(m,expected)
    failed=[];ratio=Fraction(0,1);matching=[];relative=None
    if body is None:failed.append('NO_REFERENCE')
    else:
        ratio=overlap(body['bbox'],annotation['reference_hint_detail'])
        if ratio<Fraction(1,2):failed.append('REFERENCE_HINT_IOU')
    if height<20:failed.append('REFERENCE_HEIGHT')
    hint=annotation['point_hint_detail']
    for i in ids:
        b=found[i]['bbox']
        if b[0]>=hint[0] and b[1]>=hint[1] and b[2]<=hint[2] and b[3]<=hint[3]:matching.append(i)
    if len(matching)!=1:failed.append('POINT_MATCH_COUNT')
    if body is not None and len(matching)==1:
        dot=found[matching[0]];n=dot['area'];bx,by,ex,ey=body['bbox']
        relative=[float(Fraction(dot['centroid_twice_numerator'][0]-2*n*bx,2*n*(ex-bx))),float(Fraction(dot['centroid_twice_numerator'][1]-2*n*by,2*n*(ey-by)))]
        if relative[0]<=1:failed.append('POINT_NOT_RIGHT_OF_REFERENCE')
    gates[str(t)]=dict(pass_all=not failed,failures=failed,matching_candidate_ids=matching,all_candidate_ids=ids,
                      extra_candidate_ids=[i for i in ids if i not in matching],reference_hint_iou=dict(numerator=ratio.numerator,denominator=ratio.denominator),
                      point_relative_xy=relative,point_function='UNKNOWN')
compare(summary['gates'],gates)
assert summary['P2']==('PASS_SUPPLIED_POINT_GEOMETRY_ONLY' if gates['128']['pass_all'] else 'FAIL_PRIMARY_TRANSFER_GATE')
assert summary['P3']==('PASS_BOTH_SENSITIVITIES_ONLY' if all(gates[str(t)]['pass_all'] for t in [64,192]) else 'FAIL_SENSITIVITY_TRANSFER_GATE')
assert summary['stable_all_three']==all(g['pass_all'] for g in gates.values())
for tag in ['E758_gate_v1','E758_source_v1','E758_measure_v1']:
    g=load('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
annotation_freeze=load('data/metadata/E758_annotation_freeze.json');code=load('data/metadata/E758_code_freeze.json')
assert datetime.fromisoformat(annotation_freeze['utc'])<datetime.fromisoformat(code['utc'])<datetime.fromisoformat(data['utc'])
exposure=load('data/metadata/E758_exposure_log.json');assert exposure['view_count']==2 and exposure['native_validation_final_image_or_text_body_reads']==0
assert exposure['native_textual_corpus_blocks_parsed']==0 and not exposure['future_pristine_evaluation_claimed']
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS',P1=summary['P1'],P2=summary['P2'],P3=summary['P3'],
       stable_all_three=summary['stable_all_three'],components_checked=total_components,ink_memberships_checked=ink_memberships,
       detail_context_channel_values_checked=int(detail.size),checked_bindings=len(checked),max_normalized_float_error=max_error,
       float_tolerance=1e-12,producer_imports=False,metadata_TRAIN_gate_before_decoding=True,
       native_TRAIN_image_views=2,protected_body_reads=0,point_function='UNKNOWN',external_peer_review=False,
       inherited_original_to_PNG_fidelity=True,scope_closed=True)
with (root/'results/E758/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
