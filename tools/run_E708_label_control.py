from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unlocalized_cribs import solve_crib_associations
from src.statistics.partial_map_consensus import forecast_partial_disjunction
for n in ['preregistration','qualification_code_freeze','transfer_code_freeze','transfer_input_freeze']:verify_bindings(load('data/metadata/E708_'+n+'.json')['bindings'])
cfg=load('data/metadata/E708_preregistration.json');out=Path('results/E708/v1/PREDICTIONS');out.mkdir(parents=True,exist_ok=False)
with gzip.open('results/E708/v1/INPUT/requests.jsonl.gz','rt',encoding='utf8') as f:requests=[json.loads(line) for line in f]
started=time.monotonic();done=[];bytecount=0
for q in requests:
    if time.monotonic()-started>cfg['phase_seconds'] or bytecount>=cfg['output_byte_cap']:break
    record=dict(query_id=q['query_id'],status=q['status'])
    if q['status']=='READY':
        result=solve_crib_associations(q['request'],cfg['max_nodes']);record['result']=result
        if result['status']!='COMPLETE':record['forecast_status']='CENSORED_NO_PREDICTION'
        elif not result['partial_keys']:record['forecast_status']='EMPTY_NO_PREDICTION'
        else:record.update(forecast_status='COMPLETE_EXPLICIT_CONSENSUS',forecast=forecast_partial_disjunction(q['probe_units'],[r['mapping'] for r in result['partial_keys']],q['request']['alphabet'],q['observed_scope']))
    else:record['forecast_status']='NOT_READY_NO_PREDICTION'
    b=gzip.compress(json.dumps(record,ensure_ascii=False,sort_keys=True).encode('utf8'),mtime=0)
    if bytecount+len(b)>cfg['output_byte_cap']:break
    (out/(q['query_id']+'.json.gz')).write_bytes(b);bytecount+=len(b);done.append(q['query_id']);print(dict(query=q['query_id'],status=record.get('result',{}).get('status',q['status']),maps=record.get('result',{}).get('found_partial_maps'),forecast=record['forecast_status']),flush=True)
dump(out/'phase_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),completed_queries=done,unrun_queries=[q['query_id'] for q in requests if q['query_id'] not in done],seconds=time.monotonic()-started,compressed_prediction_bytes=bytecount,truth_json_parsed=False,codebook_loaded_by_inference=False,integrity_hash_reads_not_semantic_truth_use=True,phase_cap_seconds=cfg['phase_seconds'],output_byte_cap=cfg['output_byte_cap']));print(dict(completed=len(done),unrun=len(requests)-len(done),bytes=bytecount))
