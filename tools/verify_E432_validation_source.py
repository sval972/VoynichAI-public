from pathlib import Path
import sys,io
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str(Path('environments/E400_pyarrow20').resolve()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E432_preregistration.json');verify_bindings(p['bindings']);f=load('data/metadata/E432_extracted_binding_v1.json');verify_bindings(f['bindings']);o=Path('results/E432/source_v1');assert not (o/'independent_source_audit.json').exists()
import pyarrow.parquet as pq
from PIL import Image
ledger=load('results/E401/v1/source_role_ledger.json');indices=[r['row_index'] for r in ledger if r['role']=='VAL'];assert indices==p['validation_indices']==[1,22,23,52,53];assert sha(p['source_path'])==p['source_sha256'];file=pq.ParquetFile(p['source_path']);table=file.read_row_group(0,columns=['text','im']);assert table.num_rows==80;subset=table.take(indices);assert subset.num_rows==5;source=subset.to_pylist();records=load(o/'validation_records.json');assert len(records)==5
for index,s,r in zip(indices,source,records):
    assert r['row_index']==index and r['id']==ledger[index]['id'] and r['role']==ledger[index]['role']=='VAL';assert r['raw_text']==s['text'] and r['target_codepoints']==list(map(ord,s['text']));assert Path(r['raw_image_path']).read_bytes()==s['im']['bytes'] and sha(r['raw_image_path'])==r['raw_image_sha256'] and len(s['im']['bytes'])==r['raw_image_bytes']
    with Image.open(io.BytesIO(s['im']['bytes'])) as image:assert list(image.size)==r['source_size'] and image.mode==r['source_mode'] and image.format==r['source_format']
e=load(o/'exposure_log.json');assert e['frozen_evaluation_preregistration_sha256']==sha('data/metadata/E432_preregistration.json') and e['research_materialized_rows']==indices and e['materialized_role']=='VAL' and e['FINAL_research_rows_materialized']==e['TRAIN_research_rows_materialized']==e['manual_image_views']==0
verify_bindings(f['bindings']);dump(o/'independent_source_audit.json',dict(status='pass',source_records_rawbytes_labels_roles_geometry_checked=5,audit_internal_codec_row_slots=80,audit_VAL_materializations=5,aggregate_producer_and_auditor_internal_slots=160,aggregate_materializations=10,unique_VAL_rows_exposed=5,FINAL_research_materialized=0,TRAIN_research_materialized=0,manual_views=0,frozen_evaluation_before_exposure=True,no_feature_design_or_alphabet_fitting=True));print('Frozen VAL source audit passed; internal Arrow boundary explicitly retained')
