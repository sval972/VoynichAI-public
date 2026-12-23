from pathlib import Path
from datetime import datetime,timezone
import sys,os,json,time,subprocess,importlib.util
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E400_acquisition_v2 import transfer,wheel_metadata,projection_fixture
reg=load('data/metadata/E400_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E400_metadata_host_fix_v2.json')['bindings']);start=time.perf_counter()
R=Path('results/E400/v1');assert not R.exists();R.mkdir(parents=True)
raw=Path('data/raw/E400_catmus');assert not raw.exists();raw.mkdir()
meta=transfer('https://pypi.org/pypi/pyarrow/20.0.0/json',raw/'pyarrow_release_response.json',2097152,max_redirects=0);dump(R/'package_metadata_receipt.json',meta)
assert meta['complete'] and meta['error'] is None
w=wheel_metadata(json.loads(Path(meta['path']).read_text(encoding='utf8')));dump(R/'selected_wheel_metadata.json',w)
wheel=transfer(w['url'],raw/w['filename'],67108864);dump(R/'wheel_receipt.json',wheel);assert wheel['complete'] and wheel['error'] is None and wheel['bytes']==w['size'] and wheel['sha256']==w['sha256']
target=Path('environments/E400_pyarrow20');assert not target.exists()
args=[sys.executable,'-m','pip','install','--no-index','--no-deps','--no-compile','--target',str(target.resolve()),str(Path(wheel['path']).resolve())]
proc=subprocess.run(args,capture_output=True,timeout=180);(R/'install.stdout').write_bytes(proc.stdout);(R/'install.stderr').write_bytes(proc.stderr);dump(R/'install_process.json',dict(args=args,returncode=proc.returncode));assert proc.returncode==0
sys.path.insert(0,str(target.resolve()));import pyarrow,pyarrow.parquet as pq
assert pyarrow.__version__=='20.0.0';fixture=projection_fixture(R);dump(R/'projection_fixture.json',fixture)
print(dict(package=pyarrow.__version__,projection_fixture='pass',seconds=time.perf_counter()-start),flush=True)
dataset=transfer(reg['dataset_url'],raw/reg['source_file'],67108864,expected_revision=reg['revision']);dump(R/'dataset_receipt.json',dataset)
assert dataset['complete'] and dataset['error'] is None and dataset['bytes']==reg['expected_bytes']
if dataset['expected_server_sha256'] is not None:assert dataset['sha256']==dataset['expected_server_sha256']
f=pq.ParquetFile(dataset['path'])
# Names/types and row counts only. Never inspect statistics, key-value contents or real row values.
schema=[dict(name=field.name,type=str(field.type)) for field in f.schema_arrow.remove_metadata()]
footer=dict(column_schema=schema,row_groups=f.num_row_groups,num_rows=f.metadata.num_rows,group_row_counts=[f.metadata.row_group(i).num_rows for i in range(f.num_row_groups)],statistics_inspected=False,keyvalue_contents_inspected=False,real_rows_read=0,text_or_image_columns_read=0)
dump(R/'footer_schema.json',footer)
runtime={p.as_posix():sha(p) for p in target.rglob('*') if p.is_file() and '__pycache__' not in p.parts};dump(R/'installed_runtime_hashes.json',dict(files=runtime,wheel_sha256=w['sha256'],target=target.as_posix()))
assert time.perf_counter()-start<=900
dump(R/'summary.json',dict(status='complete_pending_independent_verification',utc=datetime.now(timezone.utc).isoformat(),dataset_bytes=dataset['bytes'],dataset_sha256=dataset['sha256'],server_sha256_present=dataset['expected_server_sha256'] is not None,package_sha256=w['sha256'],package_version=pyarrow.__version__,installed_files=len(runtime),real_rows_read=0,label_or_image_exposure=False,native_exposure=False,seconds=time.perf_counter()-start))
print(dict(status='complete_pending_verification',bytes=dataset['bytes'],schema=schema,row_groups=footer['row_groups'],rows=footer['num_rows'],real_rows_read=0,seconds=time.perf_counter()-start),flush=True)
