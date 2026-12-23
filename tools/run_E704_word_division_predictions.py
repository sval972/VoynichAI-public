from pathlib import Path
from datetime import datetime,timezone
import sys,time,gzip,json
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.soft_boundary_viterbi import SoftBoundaryViterbi
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E704_'+n+'.json')['bindings'])
cfg=load('data/metadata/E704_preregistration.json');requests=read('results/E704/v1/INPUT/letterstream_requests.jsonl.gz');model=load('results/E700/v1/MODELS/frozen_models.json')['WORD_SPACE_M2'];reader=SoftBoundaryViterbi(model);out=Path('results/E704/v1/PREDICTIONS');out.mkdir(parents=True,exist_ok=False);begun=time.monotonic();done=[];stop=None
for q in requests:
    if Path(cfg['stop_marker']).exists():stop='STOP_MARKER';break
    if time.monotonic()-begun>=cfg['phase_seconds']:stop='PHASE_TIME';break
    if sum(p.stat().st_size for p in out.iterdir() if p.is_file())>=cfg['max_artifact_bytes']:stop='ARTIFACT_BYTES';break
    before=time.monotonic();wid=q['window_id'];text=q['oracle_letterstream'];n=len(text)
    if q['status']!='READY':record=dict(window_id=wid,status=q['status'])
    else:
        result=reader.viterbi(text);record=dict(window_id=wid,status='COMPLETE',oracle_letters_supplied=True,reference_cut_labels_parsed=False,reader_result=result,primary_M2_cut_witness_index=0,primary_M2_cuts=result['best_cut_witnesses'][0],FIXED_TRAIN_MEAN_PERIOD_cuts=list(range(cfg['baseline_period'],n,cfg['baseline_period']))+[n],NO_INTERNAL_GAPS_cuts=[n],seconds=time.monotonic()-before)
    with (out/(wid+'.json.gz')).open('xb') as sink:
        with gzip.GzipFile(filename='',fileobj=sink,mode='wb',mtime=0) as f:f.write(json.dumps(record,ensure_ascii=False,separators=(',',':')).encode('utf8'))
    done.append(wid);print(dict(window=wid,status=record['status'],seconds=round(time.monotonic()-before,3)),flush=True)
dump(out/'phase_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),finished_window_ids=done,unprocessed_window_ids=[q['window_id'] for q in requests if q['window_id'] not in done],stop_reason=stop,seconds=time.monotonic()-begun,oracle_letters_supplied=True,reference_cut_labels_parsed=False,raw_integrity_hash_reads_of_labels_disclosed=True))
