from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import sys,time,subprocess,json
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E230/v1');reg=load('data/metadata/E230_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph','tests.test_E228_full_cipher_helpers'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 51 tests' in q.stderr,(q.stdout,q.stderr)
# Independent literal catalog prefix propagation. Whole plaintext prefixes are
# enumerated in short cases; no production edge/state/graph code is imported.
BOOK={'x':['a','b'],'y':['b'],'xx':['aa','b'],'xy':['ab']}
def independent_reach(tokens,book,order,rate,enabled=True,whole=True):
    alphabet=set(''.join(p for v in book.values() for p in v));n=sum(len(t)+1 for t in tokens);edges=[[] for _ in range(n+1)];off=0
    for ti,text in enumerate(tokens):
        end=off+len(text)
        for i in range(len(text)):
            for glyph,values in book.items():
                if text.startswith(glyph,i):
                    dest=off+i+len(glyph)
                    if not enabled or dest==end or rate>0:
                        for plain in values:edges[off+i].append((dest,plain))
        if not enabled or ti==len(tokens)-1 or rate<1:edges[end].append((end+1,''))
        off=end+1
    states=[[] if whole else set() for _ in range(n+1)]
    if whole:states[0]=['']
    else:states[0]={''}
    for i in range(n):
        for prefix in states[i]:
            for dest,plain in edges[i]:
                text=prefix+plain
                if whole:states[dest].append(text)
                else:states[dest].add(text[-(order-1):])
    histories=[sorted({p[-(order-1):] for p in ss}) for ss in states];dense=(n+1)*sum(len(alphabet)**k for k in range(order))
    return dict(nodes=n+1,reachable_states=sum(len(h) for h in histories),full_history_states=dense,histories=histories)

short=load(O/'short.json');assert len(short)==7752;oldrows=load('results/E227/v1/grid.json');oldoff=load('results/E227/v1/disabled.json');old=oldrows+oldoff;reductions=0
for index,(z,b) in enumerate(zip(short,old)):
    enabled=index<len(oldrows);j=index if enabled else index-len(oldrows);assert(z['kind'],z['index'])==('enabled' if enabled else 'disabled',j)
    assert z['result']==b['result'];rate=F(*b['rate']) if enabled else F(3,100)
    reach=independent_reach(b['result']['tokens'],BOOK,b['order'],rate,enabled,True);assert reach==z['reachability'];assert reach['reachable_states']<=reach['full_history_states'];reductions+=bool(b['result']['tokens']) and reach['reachable_states']<reach['full_history_states']
    if index%200==0:dump(O/'audit_progress.json',dict(stage='short',cases=index+1,seconds=time.perf_counter()-begin))
    if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(stage='short',gates_not_scored=True));sys.exit(2)
longs=load(O/'long.json');oldlong=load('results/E227/v1/long.json');assert len(longs)==len(oldlong)==12
for i,(z,b) in enumerate(zip(longs,oldlong)):
    assert z['index']==i and z['result']==b['result'];assert z['reachability']==independent_reach(b['result']['tokens'],BOOK,b['order'],F(3,100),True,False)
book=defaultdict(set)
for file,isbigram in (('results/E201/v1/unigrams.jsonl',False),('results/E201/v1/bigrams.jsonl',True)):
    for line in Path(file).read_text(encoding='utf-8').splitlines():
        z=json.loads(line)
        if z['active'] and(not isbigram or z['v2_safe']):book[z['ciphertext']].add(z['plaintext'])
book={g:sorted(v) for g,v in book.items()};source=load(O/'source.json');assert len(source)==64;cases={z['case_id']:z for z in load('results/E228/v1/cases.json')};source_reductions=0;reachable=dense=0
def distance(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        row=[i]
        for j,y in enumerate(b,1):row.append(min(d[j]+1,row[j-1]+1,d[j-1]+(x!=y)))
        d=row
    return d[-1]
seen=set()
for z in source:
    key=(z['case_id'],z['arm']);assert key not in seen;seen.add(key);old=next(b for b in load(z['source_file']) if(b['case_id'],b['arm'])==key);case=cases[z['case_id']]
    assert z['result']==old['result'] and z['known_truth_weight']==old['known_truth_weight'];pred=z['result']['selected_plaintext'] or '';assert distance(case['truth'],pred)==old['edit_errors'] and(pred==case['truth'])==old['exact']
    reach=independent_reach(z['result']['tokens'],book,3,F(0) if old['rate']=='0' else F(3,100),True,False);assert reach==z['reachability'];assert reach['reachable_states']<=reach['full_history_states'];source_reductions+=reach['reachable_states']<reach['full_history_states'];reachable+=reach['reachable_states'];dense+=reach['full_history_states']
assert reductions>0 and source_reductions==64
gates=dict(all_short_dense_fields_exact=True,all_long_dense_fields_exact=True,all_source_fields_truthmetrics_exact=True,independent_reachable_topology_exact=True,no_possible_state_pruned=True,strict_reduction_and_fixtures=True)
prior=prior_checks();dump(O/'summary.json',dict(gates=gates,joint_sparse_qualification=all(gates.values()),short=7752,long=12,source=64,short_nonempty_strict_reductions=reductions,source_strict_reductions=source_reductions,source_reachable_states=reachable,source_full_history_states=dense,source_state_fraction=reachable/dense,source_cache_entries=load(O/'execution.json')['source_factor_cache_entries'],same_predictions_scores_uncertainty=True,no_new_source_or_keyrecovery_claim=True))
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=51,all7752short_and12long_E227_fields_exact=True,all64E228_result_truth_mass_editmetrics_exact=True,independent_whole_prefix_short_topology=True,independent_literal_history_long_source_topology=True,production_graph_imported=False,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
