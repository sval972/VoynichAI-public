from pathlib import Path
from datetime import datetime,timezone
import sys,time,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.joint_stream_key_fast_counts import infer_stream_keys_fast_counts
for n in ['preregistration','exact_count_adapter_binding','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze','design_freeze','input_freeze']:verify_bindings(load('data/metadata/E693_'+n+'.json')['bindings'])
cfg=load('data/metadata/E693_preregistration.json');vocab=load('results/E693/v1/INPUT/vocabularies.json')
with gzip.open('results/E693/v1/INPUT/requests.jsonl.gz','rt',encoding='utf8') as f:queries=[json.loads(line) for line in f]
out=Path('results/E693/v1/PREDICTIONS');out.mkdir(parents=True,exist_ok=False);t0=time.monotonic();finished=[];stop=None
for q in queries:
    elapsed=time.monotonic()-t0;size=sum(p.stat().st_size for p in out.iterdir() if p.is_file())
    if elapsed>=cfg['phase_seconds']:stop='PHASE_TIME';break
    if size>=cfg['max_artifact_bytes']:stop='ARTIFACT_BYTES';break
    if Path(cfg['stop_marker']).exists():stop='USER_STOP_MARKER';break
    before=time.monotonic()
    if q['status']!='READY':record=dict(query_id=q['query_id'],status=q['status'])
    else:
        request=dict(q['solver_request'],words=vocab[q['lexicon']],max_nodes=cfg['max_nodes_per_query']);result=infer_stream_keys_fast_counts(**request);record=dict(query_id=q['query_id'],result=result,seconds=time.monotonic()-before)
    # Each complete query is its own atomic gzip JSON artifact; no truth file is opened.
    dest=out/(q['query_id']+'.json.gz')
    with dest.open('xb') as sink:
        with gzip.GzipFile(filename='',fileobj=sink,mode='wb',mtime=0) as stream:stream.write(json.dumps(record,ensure_ascii=False,separators=(',',':')).encode('utf8'))
    finished.append(q['query_id']);print(dict(query=q['query_id'],status=record.get('result',record).get('status'),maps=record.get('result',{}).get('compatible_observed_maps'),seconds=round(time.monotonic()-before,3)),flush=True)
dump(out/'phase_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),completed_query_ids=finished,unprocessed_query_ids=[q['query_id'] for q in queries if q['query_id'] not in finished],stop_reason=stop,seconds=time.monotonic()-t0,node_cap=cfg['max_nodes_per_query'],truth_file_opened=False,no_cross_query_key_state=True))
