from pathlib import Path
from datetime import datetime,timezone
import sys,time,gzip,json
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unanchored_literal_search import search_unanchored
from src.statistics.space_aware_key_search import search_space_aware
for n in ['preregistration','code_freeze','books_freeze','input_freeze']:verify_bindings(load('data/metadata/E702_'+n+'.json')['bindings'])
cfg=load('data/metadata/E702_preregistration.json');models=load('results/E700/v1/MODELS/frozen_models.json');queries=read('results/E702/v1/INPUT/requests.jsonl.gz');out=Path('results/E702/v1/PREDICTIONS');out.mkdir(parents=True,exist_ok=False);begun=time.monotonic();done=[];stop=None
for q in queries:
    if Path(cfg['stop_marker']).exists():stop='STOP_MARKER';break
    if time.monotonic()-begun>=cfg['phase_seconds']:stop='PHASE_TIME';break
    if sum(p.stat().st_size for p in out.iterdir() if p.is_file())>=cfg['max_artifact_bytes']:stop='ARTIFACT_BYTES';break
    before=time.monotonic()
    if q['status']!='READY':record=dict(query_id=q['query_id'],status=q['status'])
    else:
        solver=search_unanchored if q['model_name']=='BASE_CONTINUOUS_M2' else search_space_aware;record=dict(query_id=q['query_id'],model_name=q['model_name'],result=solver(**q['search_request'],model=models[q['model_name']],seed=q['optimizer_seed'],restarts=cfg['restarts'],steps=cfg['steps']),seconds=time.monotonic()-before,truth_labels_parsed=False,integrity_hash_reads_may_include_truth_bytes=True)
    with (out/(q['query_id']+'.json.gz')).open('xb') as sink:
        with gzip.GzipFile(filename='',fileobj=sink,mode='wb',mtime=0) as f:f.write(json.dumps(record,ensure_ascii=False,separators=(',',':')).encode('utf8'))
    done.append(q['query_id']);print(dict(query=q['query_id'],status=record.get('result',record)['status'],retained=len(record.get('result',{}).get('retained_candidates',[])),seconds=round(time.monotonic()-before,2)),flush=True)
dump(out/'phase_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),finished_query_ids=done,unprocessed_query_ids=[q['query_id'] for q in queries if q['query_id'] not in done],stop_reason=stop,seconds=time.monotonic()-begun,truth_labels_parsed=False,integrity_hash_reads_of_truth_bytes_disclosed=True));print(load(out/'phase_receipt.json'))
