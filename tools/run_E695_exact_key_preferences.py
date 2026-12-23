from pathlib import Path
from itertools import islice
from datetime import datetime,timezone
import sys,time,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.anchored_literal_prior import ProductCountPrior,map_space,enumerate_maps
from src.statistics.exact_char_prior import fraction_record
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze','models_freeze','input_freeze']:verify_bindings(load('data/metadata/E695_'+n+'.json')['bindings'])
cfg=load('data/metadata/E695_preregistration.json');models={k:ProductCountPrior(m) for k,m in load('results/E695/v1/MODELS/frozen_models.json').items()};queries=read('results/E695/v1/INPUT/requests.jsonl.gz');out=Path('results/E695/v1/PREDICTIONS');out.mkdir(parents=True,exist_ok=False);begun=time.monotonic();done=[];stop=None
def limit():
    if Path(cfg['stop_marker']).exists():return 'STOP_MARKER'
    if time.monotonic()-begun>=cfg['phase_seconds']:return 'PHASE_TIME'
    if sum(p.stat().st_size for p in out.rglob('*') if p.is_file())>=cfg['max_artifact_bytes']:return 'ARTIFACT_BYTES'
    return None
for q in queries:
    stop=limit()
    if stop:break
    qid=q['query_id'];folder=out/qid;folder.mkdir();before=time.monotonic()
    if q['status']!='READY':dump(folder/'summary.json',dict(query_id=qid,status=q['status']));done.append(qid);continue
    request=q['solver_request'];space=map_space(request);assert space['maps']==q['map_space_count']
    if space['maps']>cfg['max_maps_per_condition']:
        dump(folder/'summary.json',dict(query_id=qid,status='NOT_RUN_COMBINATORIAL_BUDGET',total_observed_maps=space['maps'],maps_scored=0,map_cap=cfg['max_maps_per_condition']));done.append(qid);print(dict(query=qid,status='NOT_RUN_COMBINATORIAL_BUDGET',maps=space['maps']),flush=True);continue
    iterator=enumerate_maps(request,cfg['max_maps_per_condition']);best={};top={};toptexts={};n=0;batches=[]
    for batch_index,start in enumerate(range(0,space['maps'],cfg['batch_size'])):
        stop=limit()
        if stop:break
        records=[]
        for r in islice(iterator,cfg['batch_size']):
            values={k:p.score(r['projected_text']) for k,p in models.items()};records.append(dict(map_index=r['map_index'],assignment_indices=r['assignment_indices'],projected_text=r['projected_text'],scores={k:fraction_record(v) for k,v in values.items()}));n+=1
            for k,v in values.items():
                if k not in best or v>best[k]:best[k]=v;top[k]=[r['map_index']];toptexts[k]={r['projected_text']}
                elif v==best[k]:top[k].append(r['map_index']);toptexts[k].add(r['projected_text'])
        dest=folder/f'batch_{batch_index:04d}.jsonl.gz'
        with dest.open('xb') as sink:
            with gzip.GzipFile(filename='',fileobj=sink,mode='wb',mtime=0) as stream:
                for r in records:stream.write((json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf8'))
        batches.append(dict(path=dest.as_posix(),first_map=start,records=len(records)));print(dict(query=qid,maps_scored=n,total_maps=space['maps'],seconds=round(time.monotonic()-before,2)),flush=True)
    status='COMPLETE' if n==space['maps'] else 'CENSORED_PHASE';dump(folder/'summary.json',dict(query_id=qid,status=status,total_observed_maps=space['maps'],maps_scored=n,next_map_index=n,batches=batches,models={k:dict(best_score=fraction_record(v),top_map_indices=top[k],distinct_top_strings=len(toptexts[k])) for k,v in best.items()},seconds=time.monotonic()-before,stop_reason=stop if status!='COMPLETE' else None,global_optimum_claim=status=='COMPLETE',truth_opened=False));done.append(qid)
    if status!='COMPLETE':break
dump(out/'phase_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),finished_query_ids=done,unprocessed_query_ids=[q['query_id'] for q in queries if q['query_id'] not in done],stop_reason=stop,seconds=time.monotonic()-begun,truth_opened=False,no_cross_query_key_state=True));print(load(out/'phase_receipt.json'))
