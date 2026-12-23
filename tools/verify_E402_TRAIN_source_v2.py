from pathlib import Path
import sys,io,hashlib
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str(Path('environments/E400_pyarrow20').resolve()))
import numpy as np,pyarrow.parquet as pq
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E402_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E402_preregistration.json');verify_bindings(reg['bindings']);assert sha(reg['source_path'])==reg['source_sha256']
R=Path('results/E402/v1');indices=load('results/E401/v1/pilot_row_selection.json')['row_indices'];ledger=load('results/E401/v1/source_role_ledger.json');assert len(indices)==32 and len(set(indices))==32 and all(ledger[i]['role']=='TRAIN' and ledger[i]['raw_gen_split']=='train' for i in indices)
f=pq.ParquetFile(reg['source_path']);mixed=f.read_row_group(0,columns=['text','im']);subset=mixed.take(indices);source=subset.to_pylist();assert subset.num_rows==32
records=load(R/'training_records.json');views=dict(np.load(R/'training_views.npz'));alphabet=load(R/'alphabet.json');expected_alphabet=[None]+sorted({ord(c) for z in source for c in z['text']});assert alphabet==expected_alphabet;mapping={c:i for i,c in enumerate(alphabet) if c is not None}
failed=[];checks=0
for i,z,r in zip(indices,source,records):
    assert r['row_index']==i and r['id']==ledger[i]['id'] and r['role']=='TRAIN' and r['raw_text']==z['text'];cp=[ord(c) for c in z['text']];assert r['target_codepoints']==cp and r['target_labels']==[mapping[c] for c in cp]
    b=z['im']['bytes'];assert isinstance(b,bytes) and b==Path(r['raw_image_path']).read_bytes() and hashlib.sha256(b).hexdigest()==r['raw_image_sha256']
    with Image.open(io.BytesIO(b)) as im:
        original=list(im.size);assert original==r['source_size'];w=max(2,min(1024,round(original[0]*32/original[1])));a=np.asarray(im.convert('L').resize((w,32),Image.Resampling.BILINEAR),dtype=np.uint8)
    assert np.array_equal(a,views['row_'+str(i)]) and hashlib.sha256(a.tobytes()).hexdigest()==r['view_sha256']
    minimum=len(cp)+sum(x==y for x,y in zip(cp,cp[1:]));assert r['T']==w//2 and r['minimum_T']==minimum
    expected='READY' if len(cp)>0 and w//2>=minimum else 'CTC_INFEASIBLE';assert r['status']==expected
    if expected!='READY':failed.append(dict(row_index=i,status=expected,target_length=len(cp),minimum_T=minimum,T=w//2,source_size=original,view_size=[w,32],width_cap_compression=r['width_cap_compression']))
    checks+=1
e=load(R/'exposure_log.json');assert e['research_materialized_rows']==indices and e['protected_rows_materialized']==0 and not e['protected_features_alphabet_fitting_reports'] and e['no_pristine_internal_byte_decoding_claim']
dump(R/'source_independent_validation.json',dict(status='pass',TRAIN_rows_checked=checks,raw_images_views_targets_alphabet_and_roles_match=True,nonready_cases=failed,protected_research_values_not_materialized=True,codec_boundary_preserved=True,manual_views=0,native_exposure=False));print(dict(status='pass',TRAIN_rows_checked=checks,nonready_cases=failed))
