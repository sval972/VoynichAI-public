from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.qy_compression import QYModel
from src.statistics.matched_prediction import examples
reg=load('data/metadata/E127_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['inputs'].items():assert sha(p)==h
OUT=Path('results/E127/v1');assert not OUT.exists();OUT.mkdir(parents=True)
test=subprocess.run([sys.executable,'-m','unittest','tests.test_prospective_boundary','tests.test_qy_compression','tests.test_matched_prediction','-v'],capture_output=True,text=True,check=True);(OUT/'tests.txt').write_text(test.stdout+test.stderr,encoding='utf-8');dump(OUT/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E127_preregistration.json'),validation_text_parsed=False,final_test_used=False))
models={};roles=load('data/metadata/folio_split.json');maps=load('results/E008/v1/mapping_inventory.json')
for config in reg['configs']:
 dest=OUT/config;dest.mkdir();pool_path=f'results/E107/v1/{config}/pool.jsonl.gz';pool=readgz(pool_path)
 assert all(roles[w['group_id']]['split']=='train' for w in pool);rows=examples([w['units'] for w in pool]);y,q='y','q'
 if config.endswith('STA'):
  rules=maps[config.split('_')[0]]['scoped_rules'];y=next(r['code'] for r in rules if r['spelling']=='y');q=next(r['code'] for r in rules if r['spelling']=='q')
 model=QYModel(rows,y,q);savegz(dest/'training.jsonl.gz',rows);dump(dest/'model.json',model.snapshot())
 metadata=dict(created_utc=datetime.now(timezone.utc).isoformat(),config=config,pool=pool_path,pool_sha256=sha(pool_path),fitting_windows=len(pool),fitting_boundaries=len(rows),physical_groups=sorted({w['group_id'] for w in pool}),all_training=True,y_unit=y,q_unit=q,model= (dest/'model.json').as_posix(),model_sha256=sha(dest/'model.json'),training=(dest/'training.jsonl.gz').as_posix(),training_sha256=sha(dest/'training.jsonl.gz'),validation_text_parsed=False)
 dump(dest/'metadata.json',metadata);models[config]=metadata;print(config,len(pool),'training windows,',len(rows),'boundaries',flush=True)
code_paths=['src/statistics/prospective_boundary.py','tests/test_prospective_boundary.py','tools/prepare_prospective_models.py','tools/evaluate_prospective_validation.py','tools/verify_prospective_models.py','tools/verify_prospective_validation.py','src/statistics/qy_compression.py','src/statistics/matched_prediction.py','src/corpus/ivtff.py','src/corpus/atomic_units.py','src/statistics/spacing.py','src/statistics/window_benchmark.py']
lock=dict(created_utc=datetime.now(timezone.utc).isoformat(),registration='data/metadata/E127_preregistration.json',registration_sha256=sha('data/metadata/E127_preregistration.json'),scientific_protocol=reg['protocol'],scientific_protocol_sha256=reg['sha256'],input_hashes=reg['inputs'],code_hashes={p:sha(p) for p in code_paths},models=models,verification_reference_hashes={'data/processed/loci.jsonl':sha('data/processed/loci.jsonl')},evaluation_executable='tools/evaluate_prospective_validation.py',verification_executable='tools/verify_prospective_validation.py',allowed_validation_groups=reg['allowed_validation_groups'],allowed_validation_pages=reg['allowed_validation_pages'],excluded_named_validation_groups=reg['excluded_named_validation_groups'],validation_text_parsed=False,final_test_used=False,Arabic_reserved_used=False)
dump(OUT/'evaluation_lock.json',lock);print('Model and execution contract frozen; validation not opened.')

