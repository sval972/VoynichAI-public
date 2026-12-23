from pathlib import Path
import sys,itertools,gzip,json,time,collections,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E603_preregistration.json','data/metadata/E603_input_freeze.json','data/metadata/E603_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E603_DICTIONARY_GRAPH_MEMBERSHIP_MATRIX');out=Path('results/E603/v1');p=load('data/metadata/E603_preregistration.json');start=time.monotonic();inputs=load(out/'small_inputs.json');expected_universe=[[0],[1],[2],[0,0],[0,1],[0,2],[1,0],[0,0,0]];raws=[''.join(v) for n in range(7) for v in itertools.product('01',repeat=n)];values=[''.join(v) for n in [1,2] for v in itertools.product('01',repeat=n)];keys=[[[u,value] for u,value in enumerate(assignment)] for assignment in itertools.permutations(values,3)];assert inputs==dict(word_universe=expected_universe,raws=raws,keys=keys,dictionary_masks=list(range(256)))
def check_graph(graph,words):
    assert graph['status']=='COMPLETE' and graph['root'] in range(len(graph['nodes']));nodes=graph['nodes'];shapes=set();lengths={};reachable=set();accepted=[];stack=[(graph['root'],())]
    for sid,node in enumerate(nodes):
        assert node['state_id']==sid and type(node['terminal']) is bool and node['edges']==sorted(node['edges']) and len({u for u,v in node['edges']})==len(node['edges']);assert all(type(u) is int and u>=0 and type(child) is int and 0<=child<sid for u,child in node['edges']);shape=(node['terminal'],tuple(map(tuple,node['edges'])));assert shape not in shapes;shapes.add(shape);lo=[0] if node['terminal'] else [];hi=[0] if node['terminal'] else []
        for unit,child in node['edges']:
            if lengths[child][0] is not None:lo.append(1+lengths[child][0]);hi.append(1+lengths[child][1])
        expected=(min(lo) if lo else None,max(hi) if hi else None);assert (node['min_remaining_units'],node['max_remaining_units'])==expected;lengths[sid]=expected
    while stack:
        sid,word=stack.pop();reachable.add(sid);node=nodes[sid]
        if node['terminal']:accepted.append(word);assert len(accepted)<=len(set(map(tuple,words)))
        for unit,child in node['edges']:stack.append((child,word+(unit,)))
    assert set(accepted)==set(map(tuple,words)) and len(accepted)==len(set(map(tuple,words))) and reachable==set(range(len(nodes)));assert graph['input_words']==len(words) and graph['distinct_unit_words']==len(accepted) and graph['duplicate_input_unit_words']==len(words)-len(accepted);assert graph['unit_alphabet']==sorted({u for w in words for u in w});trie_prefixes={()}
    for word in words:
        for n in range(1,len(word)+1):trie_prefixes.add(tuple(word[:n]))
    assert graph['trie_nodes']==len(trie_prefixes)
graphs=load(out/'small_graphs.json');graph_by_mask={r['mask']:r['graph'] for r in graphs}
for row in graphs:check_graph(row['graph'],[w for i,w in enumerate(expected_universe) if row['mask']>>i&1])
summary=load(out/'summary.json');questions=0;positive=0;censored=0;blocks=[]
for path in summary['small_batches']:
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:
            r=json.loads(line);mask=r['dictionary_mask'];ki=r['key_index'];blocks.append((mask,ki));key=dict(keys[ki]);words=[w for i,w in enumerate(expected_universe) if mask>>i&1];image={''.join(key[u] for u in word) for word in words};bits=int(r['membership_bits_hex'],16);unknown=set(r['censored_raw_indices']);assert r['raw_count']==127 and all(0<=i<127 for i in unknown);witnesses=dict(r['positive_witnesses']);assert len(witnesses)==len(r['positive_witnesses'])
            for i,raw in enumerate(raws):
                questions+=1
                if i in unknown:assert not(bits>>i&1);censored+=1;continue
                actual=bool(bits>>i&1);assert actual==(raw in image)
                if actual:positive+=1;word=witnesses[i];assert word in words and ''.join(key[u] for u in word)==raw
            assert set(witnesses)=={i for i in range(127) if bits>>i&1}
    assert time.monotonic()-start<=p['max_seconds']
assert blocks==[(mask,ki) for mask in range(256) for ki in range(120)][:len(blocks)] and questions==summary['small_processed'] and positive==summary['small_positive'] and censored==summary['small_censored'];scale=load(out/'scale_inputs.json');rng=random.Random(20261014);generated=set();attempts=0
while len(generated)<2000:generated.add(tuple(rng.randrange(32) for _ in range(rng.randrange(3,13))));attempts+=1
words=[list(w) for w in sorted(generated)];key={u:format(u,'05b') for u in range(32)};qs=[]
for word in words:
    raw=''.join(key[u] for u in word);qs.extend([raw,('1' if raw[0]=='0' else '0')+raw[1:]])
lengths=[n for n in range(1,60) if n%5]
for _ in range(1000):qs.append(''.join(str(rng.randrange(2)) for _ in range(rng.choice(lengths))))
assert scale==dict(seed=20261014,generation_attempts=attempts,words=words,key=[[u,v] for u,v in key.items()],queries=qs);g=load(out/'scale_graph.json');check_graph(g,words);image={''.join(key[u] for u in word) for word in words};scount=0;scale_positive=0;scale_unknown=0
with gzip.open(out/'scale_results.jsonl.gz','rt',encoding='utf8') as f:
    for i,line in enumerate(f):
        rec=json.loads(line);assert rec['query_id']==i;r=rec['result'];scount+=1
        if r['status']=='CENSORED':assert r['matched'] is None;scale_unknown+=1;continue
        assert r['status']=='COMPLETE' and r['matched']==(qs[i] in image) and r['bound_words_only'] and r['witnesses_not_exhaustive_or_unique']
        if r['matched']:scale_positive+=1;word=r['witness_word'];assert word in words and ''.join(key[u] for u in word)==qs[i]
        else:assert r['witness_word'] is None
assert scount==summary['scale_processed'] and scale_unknown==summary['scale_censored'] and 'Ran 12 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');complete=questions==3901440 and scount==5000 and censored==scale_unknown==0;assert time.monotonic()-start<=p['max_seconds'];dump(out/'independent_dictionary_graph_audit.json',dict(status='pass_dictionary_language_and_known_key_image_audit',P1=True,P2=True,P3=True,P4=complete,P5=True,small_questions=questions,small_positive=positive,small_negative=questions-positive-censored,small_censored=censored,scale_questions=scount,scale_positive=scale_positive,scale_negative=scount-scale_positive-scale_unknown,scale_censored=scale_unknown,all_complete=complete,small_graphs=len(graphs),scale_trie_nodes=g['trie_nodes'],scale_shared_states=len(g['nodes']),no_compiler_or_matcher_import=True,no_native_or_unknown_key_inference=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',complete=complete,small_questions=questions,scale_questions=scount,scale_trie=g['trie_nodes'],scale_states=len(g['nodes'])))
