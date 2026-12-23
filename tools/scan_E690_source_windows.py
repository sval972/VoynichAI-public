from pathlib import Path
from collections import Counter
import sys,gzip,json,time
sys.path.insert(0,str(Path.cwd()))
from src.corpus.whitespace_word_runs import source_window_origin
from src.statistics.boundary_window_features import window_denominators,matching_windows
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','source_code_freeze','source_input_freeze']:verify_bindings(load('data/metadata/E690_'+n+'.json')['bindings'])
cfg=load('data/metadata/E690_preregistration.json');source=load('results/E690/v1/INPUT/summary.json');assert source['status']=='COMPLETE';grid=load('results/E690/v1/INPUT/feature_grid.json');features=[tuple(r['key']) for r in grid];lengths=sorted({r['window_length'] for r in grid});denoms={str(length):Counter() for length in lengths};counts={str(i):Counter() for i in range(len(features))};out=Path('results/E690/v1/ANALYSIS');out.mkdir(exist_ok=False);start=time.monotonic();runs=matches=0;stop=None
with gzip.open('results/E690/v1/INPUT/all_literal_word_runs.jsonl.gz','rt',encoding='utf8') as source_handle,gzip.GzipFile(filename=str(out/'all_matching_source_windows.jsonl.gz'),mode='xb',mtime=0) as handle:
    for s in source_handle:
        run=json.loads(s)
        for length in lengths:denoms[str(length)].update(window_denominators(run,length))
        for m in matching_windows(run,features):
            origin=source_window_origin(run,*m['joined_interval']);record=dict(**m,origin=origin)
            for i in m['feature_ids']:counts[str(i)][origin['stratum']]+=1
            handle.write((json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n').encode());matches+=1
        handle.flush();runs+=1
        if Path(cfg['stop_marker']).exists():stop='STOP_MARKER';break
        if time.monotonic()-start>=cfg['phase_seconds']:stop='TIME_LIMIT';break
        if handle.tell()>=cfg['max_artifact_bytes']:stop='ARTIFACT_LIMIT';break
        if runs%10000==0:print(dict(completed_runs=runs,matching_windows=matches),flush=True)
assert stop or runs==source['source_runs'];dump(out/'source_feature_counts.json',{i:dict(c) for i,c in counts.items()});dump(out/'window_denominators.json',{i:dict(c) for i,c in denoms.items()});dump(out/'summary.json',dict(status='COMPLETE' if stop is None else 'CENSORED',stop_reason=stop,completed_runs=runs,total_runs=source['source_runs'],unprocessed_runs=source['source_runs']-runs,matching_windows=matches,scanned_window_positions=sum(sum(c.values()) for c in denoms.values()),feature_matches=sum(sum(c.values()) for c in counts.values()),seconds=time.monotonic()-start,all_matching_occurrences_retained=True,no_native_dictionary_created=True));print(load(out/'summary.json'))
