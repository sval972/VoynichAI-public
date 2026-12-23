from pathlib import Path
from itertools import combinations
from collections import defaultdict
from fractions import Fraction as F
import json,sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.run_E211_context_graph import serialize
from tools.E244_literal_forward_oracle import numeric
from src.statistics.length_conditioned_channel_graph import LengthConditionedChannelGraph
O=Path('results/E254/v1');reg=load('data/metadata/E254_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
amend=load('data/metadata/E254_mapping_audit_amendment_v2.json')
for p,h in amend['preserved'].items():assert sha(p)==h
assert sha(__file__)==amend['verifier_v2_sha256']
assert not (O/'validation.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E246_supplied_length_key_helpers','tests.test_E244_literal_forward_oracle','tests.test_compiled_length_channel_key','tests.test_compiled_channel_key','tests.test_alternating_channel_key','tests.test_length_conditioned_channel_graph','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph','tests.test_E240_three_cycle_helpers'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 157 tests' in q.stderr,(q.stdout,q.stderr)
letters=load('results/E218/v1/letters.json');rank={a:i for i,a in enumerate(letters)};W={tuple(letters[i] for i in r['term']):F(*r['weight'])/23 for r in load('results/E221/v1/context_weights.json')['EN']['3']};req=load('results/E249/v1/requests.json');truth=load('results/E249/v1/audit_only_truth.json');recovery=load('results/E249/v1/recovery_rows.json');first=next(r['request_index'] for r in recovery if r['rate']=='0.03' and not r['exact_request']);companion=next(r['request_index'] for r in recovery if r['rate']=='0' and r['language']==recovery[first]['language'] and r['replicate']==recovery[first]['replicate']);assert reg['request_indices']==[first,companion]==[0,5];catalog=defaultdict(set)
for name,binary in (('unigrams',False),('bigrams',True)):
    for line in Path('results/E201/v1/'+name+'.jsonl').read_text(encoding='utf-8').splitlines():
        r=json.loads(line)
        if r['active'] and(not binary or r['v2_safe']):catalog[r['ciphertext']].add(r['plaintext'])
oldrep=next(r for r in load('results/E223/v1/audit_only_truth.json') if r['language']=='EN' and r['size']=='POOLED' and r['kind']=='natural' and r['replicate']==1)
def edit(a,b):
    row=list(range(len(b)+1))
    for i,c in enumerate(a,1):
        new=[i]
        for j,d in enumerate(b,1):new.append(min(new[-1]+1,row[j]+1,row[j-1]+(c!=d)))
        row=new
    return row[-1]
count=neighbors=lex=conditional=0;summary=[]
def check(r,e):
    global count
    k=e['key'];book={g:[''.join(letters[k[rank[a]]] for a in p) for p in ps] for g,ps in r['book'].items()};score=F(1)
    for tokens,z in zip(r['streams'],e['records']):
        t=z['selected_plaintext'];assert len(t)==120;got=numeric(book,tokens,F(r['rate']),W,[t],120);expected=(z['paths'],F(*z['total_weight']),F(*z['best_path_weight']),z['best_paths'],[F(*z['selected_stream_weight'])]);assert got==expected;assert F(*z['selected_stream_conditional_mass'])==got[4][0]/got[1];score*=got[2];count+=1
    assert score==F(*e['best_path_product']);assert F(*e['total_mass'])==__import__('functools').reduce(lambda a,b:a*F(*b['total_weight']),e['records'],F(1));assert e['joint_paths']==__import__('math').prod(z['paths'] for z in e['records']);return score
def metric(e,tr,ps):
    text=[r['selected_plaintext'] for r in e['records']];k=e['key'];obs=tr['truth_observed_symbols'];return dict(edit_errors=sum(edit(a,b) for a,b in zip(tr['truth_streams'],text)),exact_messages=sum(a==b for a,b in zip(tr['truth_streams'],text)),observed_key_agreement=sum(k[i]==tr['truth_key'][i] for i in obs)/len(obs),possible_key_agreement=sum(k[i]==tr['truth_key'][i] for i in ps)/len(ps))
def lexical(r,e):
    global lex
    k=e['key'];book={g:[''.join(letters[k[rank[a]]] for a in p) for p in ps] for g,ps in r['book'].items()};g=LengthConditionedChannelGraph(book,{p[0]:v for p,v in W.items() if len(p)==1},{p:v for p,v in W.items() if len(p)==2},F(r['rate']),{p:v for p,v in W.items() if len(p)==3})
    for tokens,z in zip(r['streams'],e['records']):
        expected=serialize(g.parse_length(tokens,120));assert {k:v for k,v in expected.items() if k!='score_scope'}=={k:v for k,v in z.items() if k!='score_scope'};lex+=1
selections=load(O/'selections.json')
for index,selection in zip(reg['request_indices'],selections):
    r=req[index];tr=truth[index];mapping=oldrep['plaintext_to_symbol'];expected={g:sorted({''.join(letters[mapping[rank[a]]] for a in p) for p in ps}) for g,ps in sorted(catalog.items())};assert r['book']==expected and tr['replicate']==1 and tr['language']=='EN' and r['lengths']==[120]*4;old=load(f'results/E249/v1/searches/{index:02d}.json')['result']['candidate_models']['EN'];baseline=load(O/f'baseline_{index:02d}.json');known=load(O/f'truekey_{index:02d}.json');key=old['selected_key'];assert baseline['key']==key and baseline['records']==old['selected_records'] and baseline['best_path_product']==old['selected_score'];assert known['key']==tr['truth_key'];base=check(r,baseline);ks=check(r,known);assert ks>base and [z['selected_plaintext'] for z in known['records']]==tr['truth_streams'];ps=selection['possible_basis_symbols'];assert ps==recovery[index]['possible_basis_symbols'];assert selection['baseline_metrics']==metric(baseline,tr,ps)
    # Independently hold the old base readings fixed for every conditional swap.
    inverse=[None]*23
    for i,v in enumerate(key):inverse[v]=i
    streams=[[inverse[rank[a]] for a in z['selected_plaintext']] for z in baseline['records']]
    def context(k):
        factor=F(1)
        for stream in streams:
            h=''
            for i in stream:a=letters[k[i]];factor*=W[tuple((h+a)[-3:])];h=(h+a)[-2:]
        return factor
    oldfactor=context(key)
    for a,b in combinations(range(23),2):
        k=list(key);k[a],k[b]=k[b],k[a];assert context(k)<=oldfactor;conditional+=1
    rows=[a for p in sorted((O/'units').glob(f'{index:02d}_*.jsonl.gz')) for a in readgz(p)];assert len(rows)==253;better=tied=worse=0;winner=None
    for j,((a,b),z) in enumerate(zip(combinations(range(23),2),rows)):
        k=list(key);k[a],k[b]=k[b],k[a];assert z['move_index']==j and z['pair']==[a,b] and z['result']['key']==k;score=check(r,z['result']);assert z['metrics']==metric(z['result'],tr,ps);better+=score>base;tied+=score==base;worse+=score<base;neighbors+=1
        if score>base and(winner is None or score>F(*winner['result']['best_path_product']) or score==F(*winner['result']['best_path_product']) and tuple(k)<tuple(winner['result']['key'])):winner=z
        if (j+1)%32==0 or j==252:
            dump(O/'audit_progress.json',dict(request_index=index,candidates=j+1,numeric_records=count,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
            if time.perf_counter()-begin>5400:dump(O/'audit_incomplete.json',dict(request_index=index,candidates=j+1,gates_not_scored=True));sys.exit(2)
    chosen=baseline if winner is None else winner['result'];assert selection['chosen_move_index']==(None if winner is None else winner['move_index']) and selection['chosen_result']==chosen and selection['chosen_metrics']==metric(chosen,tr,ps);lexical(r,baseline);lexical(r,known);lexical(r,chosen);summary.append(dict(request_index=index,rate=r['rate'],improving_full_swaps=better,equal_full_swaps=tied,worsening_full_swaps=worse,full_single_swap_stop=better==0,chosen_move_index=selection['chosen_move_index'],chosen_pair=None if winner is None else winner['pair'],baseline_metrics=selection['baseline_metrics'],chosen_metrics=selection['chosen_metrics'],true_key_better_than_baseline=True))
assert (count,neighbors,lex,conditional)==(2040,506,24,506);pred=dict(improving_full_swap_at_loss=summary[0]['improving_full_swaps']>0,improving_full_swap_at_zero=summary[1]['improving_full_swaps']>0,chosen_reduces_errors_both=all(r['chosen_metrics']['edit_errors']<r['baseline_metrics']['edit_errors'] for r in summary));prior=prior_checks();dump(O/'case_rows.json',summary);dump(O/'summary.json',dict(predictions=pred,joint_diagnostic_prediction_pass=all(pred.values()),all_integrity_checks_pass=True,candidates=506,no_global_cycle_climb_or_native_claim=True));dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=157,independent_literal_numeric_message_records=2040,independent_full_swap_scores=506,independent_conditional_swaps=506,qualified_independent_lexical_message_replays=24,all_key_source_metrics_choices_exact=True,no_compiled_graph_import_for_expected=True,other_large_candidate_lexical_extrema_limit=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
