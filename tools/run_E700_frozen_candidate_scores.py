from pathlib import Path
from datetime import datetime,timezone
import sys,time,gzip,json
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.anchored_literal_prior import ProductCountPrior
from src.statistics.exact_char_prior import fraction_record
from src.statistics.scaled_boundary_interval import ScaledBoundaryInterval
for n in ['preregistration','oracle_code_freeze','oracle_output_freeze','transfer_code_freeze','neighbor_freeze','models_freeze','input_freeze']:verify_bindings(load('data/metadata/E700_'+n+'.json')['bindings'])
cfg=load('data/metadata/E700_preregistration.json');models=load('results/E700/v1/MODELS/frozen_models.json');base=ProductCountPrior(models['BASE_CONTINUOUS_M2']);space=ScaledBoundaryInterval(models['WORD_SPACE_M2']);queries=read('results/E700/v1/INPUT/candidate_text_requests.jsonl.gz');out=Path('results/E700/v1/PREDICTIONS');out.mkdir(parents=True,exist_ok=False);done=[];begun=time.monotonic();stop=None
for q in queries:
    if Path(cfg['stop_marker']).exists():stop='STOP_MARKER';break
    if time.monotonic()-begun>=cfg['phase_seconds']:stop='PHASE_TIME';break
    if sum(p.stat().st_size for p in out.iterdir() if p.is_file())>=cfg['max_artifact_bytes']:stop='ARTIFACT_BYTES';break
    before=time.monotonic();scores=[]
    for item in q['candidates']:scores.append(dict(candidate_id=item['candidate_id'],BASE_CONTINUOUS_M2_probability=fraction_record(base.score(item['letterstream'])),WORD_SPACE_M2_interval=space.bound(item['letterstream'],cfg['precision_bits'])))
    record=dict(query_id=q['query_id'],status='COMPLETE' if q['status']=='READY' else q['status'],candidate_scores=scores,seconds=time.monotonic()-before,teacher_labels_parsed=False,integrity_hash_reads_may_include_truth_bytes=True)
    with (out/(q['query_id']+'.json.gz')).open('xb') as sink:
        with gzip.GzipFile(filename='',fileobj=sink,mode='wb',mtime=0) as stream:stream.write(json.dumps(record,ensure_ascii=False,separators=(',',':')).encode('utf8'))
    done.append(q['query_id']);print(dict(query=q['query_id'],status=record['status'],candidates=len(scores),seconds=round(time.monotonic()-before,2)),flush=True)
dump(out/'phase_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),finished_query_ids=done,unprocessed_query_ids=[q['query_id'] for q in queries if q['query_id'] not in done],seconds=time.monotonic()-begun,stop_reason=stop,truth_labels_parsed=False,integrity_hash_reads_of_truth_bytes_disclosed=True))
