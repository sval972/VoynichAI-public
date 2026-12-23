"""Generate the new dispatcher by explicit code-only adaptation of qualified I/O."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=(ROOT/'tools/gate_oracle_runner.py').read_text(encoding='utf-8')
p=p.replace('import argparse,hashlib,json,os,re,subprocess,sys,time','import argparse,gzip,hashlib,json,os,re,subprocess,sys,time')
p=p.replace('target-category oracle dispatcher','event-first production dispatcher')
p=p.replace("'results/E2239/producer.json.gz':'358b7b5d47b0122fc566f54bf7ef4daeee914ac44595e2e5ab590910fd5f9eed'","'results/E2240/producer.json.gz':'85c2c750b9a4840dc8705e71e84705ef6e030ad9cf41c7d4680af1e561160958'")
p=p.replace('results/E2239/producer_models.json.gz','results/E2240/producer_models.json.gz')
p=p.replace('DERIVED_TRAIN_GATE_ORACLE_NEAR','DERIVED_TRAIN_POST_EVENT_IDENTITY').replace('OWNED_GATE_ORACLE_TRAIN','OWNED_POST_EVENT_TRAIN')
p=p.replace('HARD_SECONDS=1200','HARD_SECONDS=6000').replace('MAIN_BYTES=32*1024**2','MAIN_BYTES=64*1024**2').replace('PACKAGE_BYTES=128*1024**2','PACKAGE_BYTES=256*1024**2')
p=p.replace('20261122_gate_oracle/owned','20261122_post_event/owned').replace('from tools import gate_oracle_study as study','from tools import post_event_study as study')
p=p.replace("def checkpoint(row):progress.write(encode(row));progress.flush();assert progress.tell()<5*1024**2;budget()",'''def checkpoint(row):
                progress.write(encode(row));progress.flush();assert progress.tell()<5*1024**2;budget()
                if row.get('stage')=='EARLY_COST_PROJECTION' and a.owned:
                    projection=time.perf_counter()-START+row['projected_remaining_seconds']
                    write(out+'/'+phase+'_early_cost_projection.json',dict(projected_total_seconds=projection,qualification_safety_multiplier=1.5,passes=1.5*projection<HARD_SECONDS,planning_screen_only=True,batch=row))
                    assert 1.5*projection<HARD_SECONDS,'COST_PARK_EARLY_OWNED_PROJECTION' ''')
p=p.replace("assert seals==0 and value['globals_sealed_before_any_query_forecast'];seals+=1","assert seals==0 and value['globals_sealed_before_any_query_forecast'] and value['post_event_weights_sealed_before_queries'];seals+=1")
p=p.replace("checkpoint(dict(stage='ALL_FIXED_MODELS_SEALED',fits=10))","checkpoint(dict(stage='ALL_FIXED_AND_RESERVE_IDENTITY_MODELS_SEALED',fits=10,new_free_scalars=20))")
old="data=study.evaluate(*params,shape['split'],shape['folds'],a.owned,phase=='auditor',budget,checkpoint,seal)"
new='''genpath=out+'/'+phase+'_generations.jsonl.gz';genbytes=0
            with resolved(genpath).open('xb') as genraw,gzip.GzipFile(filename='',fileobj=genraw,mode='wb',mtime=0) as genfile:
                def generated(row):
                    nonlocal genbytes
                    encoded=encode(row);genbytes+=len(encoded);assert genbytes<64*1024**2
                    genfile.write(encoded);return hashlib.sha256(encoded).hexdigest()
                data=study.evaluate(*params,shape['split'],shape['folds'],a.owned,phase=='auditor',budget,checkpoint,seal,generated)
            outputs[genpath]=digest(genpath)'''
assert old in p;p=p.replace(old,new)
p=p.replace("maximum=compare(read_archive(out+'/producer.json.gz',parent['outputs'][out+'/producer.json.gz']),data)","maximum=compare(read_archive(out+'/producer.json.gz',parent['outputs'][out+'/producer.json.gz']),data)\n                assert parent['outputs'][out+'/producer_generations.jsonl.gz']==outputs[genpath],'Generated texts differ across P/A'")
p=p.replace('new_generations=0,protected_source_admissions=0','new_generations=data[\'new_generation_words\'],protected_source_admissions=0')
(ROOT/'tools/post_event_runner.py').write_text(p,encoding='utf-8')
print('NEW_POST_EVENT_DISPATCHER_WRITTEN_CODE_ONLY')
