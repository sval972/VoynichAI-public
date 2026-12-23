from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.finite_dictionary_dag import compile_dictionary,match_bound_output
p=load('data/metadata/E603_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E603_input_freeze.json')['bindings']);check_guard('E603_DICTIONARY_GRAPH_PREPARATION');out=Path('results/E603/v1');(out/'small_batches').mkdir(exist_ok=False);inputs=load(out/'small_inputs.json');start=time.monotonic();graphs=[];batches=[];processed=0;positive=0;censored=0;complete_small=True
for mask in inputs['dictionary_masks']:
    words=[w for i,w in enumerate(inputs['word_universe']) if mask>>i&1];graph=compile_dictionary(words,p['max_trie_nodes']);assert graph['status']=='COMPLETE';graphs.append(dict(mask=mask,graph=graph));rows=[]
    for key_index,bindings in enumerate(inputs['keys']):
        if time.monotonic()-start>=p['max_seconds']:complete_small=False;break
        key=dict(bindings);bits=0;witnesses=[];unknown=[]
        for raw_index,raw in enumerate(inputs['raws']):
            r=match_bound_output(graph,raw,key,p['max_match_states']);processed+=1
            if r['status']=='CENSORED':unknown.append(raw_index);censored+=1
            elif r['matched']:bits|=1<<raw_index;positive+=1;witnesses.append([raw_index,r['witness_word']])
        rows.append(dict(dictionary_mask=mask,key_index=key_index,membership_bits_hex=hex(bits),positive_witnesses=witnesses,censored_raw_indices=unknown,raw_count=127))
    path=out/'small_batches'/f'mask_{mask:03d}.jsonl.gz';savegz(path,rows);batches.append(path.as_posix());dump(out/'progress.json',dict(masks=len(graphs),processed_small=processed,positive=positive,censored=censored,seconds=time.monotonic()-start))
    if mask%16==0:print(dict(mask=mask,questions=processed,seconds=time.monotonic()-start),flush=True)
    if not complete_small:break
dump(out/'small_graphs.json',graphs);scale=load(out/'scale_inputs.json');scale_graph=compile_dictionary(scale['words'],p['max_trie_nodes']);assert scale_graph['status']=='COMPLETE';dump(out/'scale_graph.json',scale_graph);scale_results=[]
if complete_small:
    key=dict(scale['key'])
    for i,raw in enumerate(scale['queries']):
        if time.monotonic()-start>=p['max_seconds']:break
        scale_results.append(dict(query_id=i,result=match_bound_output(scale_graph,raw,key,p['max_match_states'])))
savegz(out/'scale_results.jsonl.gz',scale_results);assert sum(s.stat().st_size for s in out.rglob('*') if s.is_file())<=p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if processed==3901440 and len(scale_results)==5000 else 'TIME_CENSORED',small_processed=processed,small_registered=3901440,small_positive=positive,small_negative=processed-positive-censored,small_censored=censored,small_batches=batches,scale_processed=len(scale_results),scale_registered=5000,scale_censored=sum(r['result']['status']=='CENSORED' for r in scale_results),scale_trie_nodes=scale_graph['trie_nodes'],scale_shared_states=len(scale_graph['nodes']),seconds=time.monotonic()-start,no_native_or_unknown_key_inference=True));print(load(out/'summary.json'))
