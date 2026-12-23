from pathlib import Path
from datetime import datetime,timezone
import sys,io,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str(Path('environments/E400_pyarrow20').resolve()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E432_validation_selection import materialize_validation
p=load('data/metadata/E432_preregistration.json');verify_bindings(p['bindings']);assert sha(p['source_path'])==p['source_sha256'];o=Path('results/E432/source_v1');o.mkdir(parents=True,exist_ok=False);(o/'raw_validation_images').mkdir();start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E432_validation_selection'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 6 tests' in q.stderr
import pyarrow.parquet as pq
from PIL import Image
ledger=load('results/E401/v1/source_role_ledger.json');indices=p['validation_indices'];values=materialize_validation(pq.ParquetFile(p['source_path']),ledger,indices)
# Document exposure immediately after materialization and before downstream interpretation.
dump(o/'exposure_log.json',dict(utc=datetime.now(timezone.utc).isoformat(),frozen_evaluation_preregistration_sha256=sha('data/metadata/E432_preregistration.json'),source_sha256=p['source_sha256'],internal_codec_row_slots=80,research_materialized_rows=indices,materialized_role='VAL',unique_locally_new_research_rows=5,FINAL_research_rows_materialized=0,TRAIN_research_rows_materialized=0,manual_image_views=0,no_feature_design_alphabet_fitting_training_or_parameter_selection=True,no_pristine_internal_byte_decoding_claim=True,no_native_exposure=True))
records=[]
for index,z in zip(indices,values):
    assert type(z['text']) is str and isinstance(z['im'],dict) and isinstance(z['im']['bytes'],bytes);b=z['im']['bytes'];path=o/'raw_validation_images'/('row_'+str(index)+'.bin');path.write_bytes(b)
    with Image.open(io.BytesIO(b)) as im:assert im.width*im.height<=25000000;size=list(im.size);mode=im.mode;fmt=im.format
    records.append(dict(row_index=index,id=ledger[index]['id'],role='VAL',raw_text=z['text'],target_codepoints=list(map(ord,z['text'])),raw_image_path=path.as_posix(),raw_image_sha256=sha(path),raw_image_bytes=len(b),source_size=size,source_mode=mode,source_format=fmt))
dump(o/'validation_records.json',records);dump(o/'extraction_stage.json',dict(status='pass',seconds=time.monotonic()-start,VAL_materialized=5,FINAL_materialized=0,TRAIN_materialized=0,python_version=sys.version));print('Five frozen VAL rows extracted for evaluation only; FINAL remains closed')
