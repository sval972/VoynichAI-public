from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E401_preregistration.json');verify_bindings(reg['bindings']);assert sha(reg['source_path'])==reg['source_sha256']
sys.path.insert(0,str(Path('environments/E400_pyarrow20').resolve()));import pyarrow.parquet as pq
f=pq.ParquetFile(reg['source_path']);t=f.read_row_group(0,columns=['shelfmark','gen_split']);assert t.column_names==['shelfmark','gen_split'];source=t.to_pylist();ledger=load('results/E401/v1/source_role_ledger.json');assert len(source)==len(ledger)==80
for i,(raw,z) in enumerate(zip(source,ledger)):
    role='PROTECTED_UNKNOWN';s=raw['shelfmark'];g=raw['gen_split']
    if type(s) is str and s.strip():
        if g=='train':role='TRAIN'
        elif g in ['val','dev','validation']:role='VAL'
        elif g=='test':role='FINAL'
    assert z==dict(id=reg['source_sha256']+':row'+str(i),row_index=i,source_file=reg['source_path'],source_directory='train',raw_shelfmark=s,raw_gen_split=g,role=role,page_writer_independence='UNKNOWN')
train=[i for i,z in enumerate(ledger) if z['role']=='TRAIN'];sel=load('results/E401/v1/pilot_row_selection.json');assert sel['row_indices']==train[:32] and not sel['labels_opened'] and not sel['images_opened']
summary=load('results/E401/v1/summary.json');assert summary['role_counts']==dict(Counter(z['role'] for z in ledger)) and summary['eligible_train_rows']==len(train)
dump(Path('results/E401/v1/independent_validation.json'),dict(status='pass',rows=80,columns_read=['shelfmark','gen_split'],role_counts=summary['role_counts'],pilot_rows=len(sel['row_indices']),protected_labels_images_and_native_closed=True,predictions=summary['predictions']));print(dict(status='pass',role_counts=summary['role_counts'],pilot_rows=len(sel['row_indices'])))
