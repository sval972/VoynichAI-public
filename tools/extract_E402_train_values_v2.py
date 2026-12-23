from pathlib import Path
from datetime import datetime,timezone
import sys,io,hashlib,time,unittest
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str(Path('environments/E400_pyarrow20').resolve()))
import numpy as np,pyarrow.parquet as pq
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E402_selection_v2 import materialize_train
reg=load('data/metadata/E402_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E402_runtime_split_v2.json')['bindings']);assert sha(reg['source_path'])==reg['source_sha256']
R=Path('results/E402/v1');assert load(R/'scientific_qualification.json')['status']=='pass' and load(R/'expected_infeasible_fixture.json')['status']=='pass';start=time.perf_counter()
assert not (R/'training_records.json').exists()
test=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E402_selection_v2'));assert test.wasSuccessful()
def minimum_steps(target):return len(target)+sum(a==b for a,b in zip(target,target[1:]))
ledger=load('results/E401/v1/source_role_ledger.json');indices=load('results/E401/v1/pilot_row_selection.json')['row_indices'];assert len(indices)==32
values=materialize_train(pq.ParquetFile(reg['source_path']),ledger,indices)
records=[];views={};texts=[]
for index,z in zip(indices,values):
    rec=dict(row_index=index,id=ledger[index]['id'],role='TRAIN',status='NOT_READY');text=z['text'];image=z['im'];assert type(text) is str
    rec.update(raw_text=text,target_codepoints=[ord(c) for c in text]);texts.append(text)
    if isinstance(image,dict) and isinstance(image.get('bytes'),bytes):
        b=image['bytes'];p=R/'raw_train_images'/('row_'+str(index)+'.bin');p.write_bytes(b);rec.update(raw_image_path=p.as_posix(),raw_image_bytes=len(b),raw_image_sha256=hashlib.sha256(b).hexdigest())
        try:
            with Image.open(io.BytesIO(b)) as im:
                size=list(im.size);assert im.width*im.height<=25000000;source_format=im.format;w=max(2,min(1024,round(im.width*32/im.height)));a=np.array(im.convert('L').resize((w,32),Image.Resampling.BILINEAR),dtype=np.uint8)
            views['row_'+str(index)]=a;rec.update(source_size=size,source_format=source_format,view_size=[w,32],view_sha256=hashlib.sha256(a.tobytes()).hexdigest(),width_cap_compression=round(size[0]*32/size[1])>1024,T=w//2,minimum_T=minimum_steps(rec['target_codepoints']),status='READY' if bool(text) and w//2>=minimum_steps(rec['target_codepoints']) else 'CTC_INFEASIBLE')
        except (OSError,ValueError,AssertionError) as e:rec['failure']=repr(e)
    else:rec['failure']='MISSING_EMBEDDED_IMAGE_BYTES'
    records.append(rec)
alphabet=[None]+sorted({ord(c) for s in texts for c in s});mapping={c:i for i,c in enumerate(alphabet) if c is not None}
for z in records:z['target_labels']=[mapping[c] for c in z['target_codepoints']]
dump(R/'training_records.json',records);dump(R/'alphabet.json',alphabet);np.savez_compressed(R/'training_views.npz',**views)
dump(R/'exposure_log.json',dict(utc=datetime.now(timezone.utc).isoformat(),source_sha256=reg['source_sha256'],internal_codec_row_slots=80,research_materialized_rows=indices,materialized_role='TRAIN',protected_rows_materialized=0,protected_features_alphabet_fitting_reports=False,no_pristine_internal_byte_decoding_claim=True,manual_image_views=0,native_exposure=False))
dump(R/'extraction_stage.json',dict(status='pass',python_version=sys.version,numpy_version=np.__version__,TRAIN_materialized=32,protected_materialized=0,seconds=time.perf_counter()-start))
print(dict(stage='TRAIN_extraction',rows=32,ready=sum(z['status']=='READY' for z in records),protected_materialized=0,seconds=time.perf_counter()-start),flush=True)
