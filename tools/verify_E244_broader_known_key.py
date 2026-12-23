from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from itertools import product
import sys,time,subprocess,json
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
from tools.E244_literal_forward_oracle import numeric
from src.statistics.length_conditioned_channel_graph import LengthConditionedChannelGraph
O=Path('results/E244/v1');reg=load('data/metadata/E244_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E244_literal_forward_oracle','tests.test_length_conditioned_channel_graph','tests.test_sparse_trigram_channel_graph','tests.test_trigram_channel_graph'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 69 tests' in q.stderr,(q.stdout,q.stderr)
book=defaultdict(set)
for name,binary in (('results/E201/v1/unigrams.jsonl',False),('results/E201/v1/bigrams.jsonl',True)):
    for line in Path(name).read_text(encoding='utf-8').splitlines():
        r=json.loads(line)
        if r['active'] and(not binary or r['v2_safe']):book[r['ciphertext']].add(r['plaintext'])
book={g:sorted(ps) for g,ps in book.items()};letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');W={model:{tuple(letters[i] for i in r['term']):F(*r['weight'])/23 for r in export[model]['3']} for model in ('LA','EN')};G={};rowchecks=0
for model,w in W.items():
    for h in [()]+[(a,) for a in letters]+list(product(letters,repeat=2)):assert sum((w[h+(a,)] for a in letters),F(0))==1;rowchecks+=1
    for rate in ('0','0.03'):G[model,rate]=LengthConditionedChannelGraph(book,{p[0]:v for p,v in w.items() if len(p)==1},{p:v for p,v in w.items() if len(p)==2},F(rate),{p:v for p,v in w.items() if len(p)==3})
def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        new=[i]
        for j,y in enumerate(b,1):new.append(min(row[j]+1,new[j-1]+1,row[j-1]+(x!=y)))
        row=new
    return row[-1]
rows=[];checks=0;cases=load('results/E243/v1/cases.json');oldgroups=load('results/E243/v1/candidate_groups.json');roles=load('results/E212/v2/roles_frozen.json')
for i,c in enumerate(cases):
    m=c['message'];original=load(c['original_source_file']);assert sha(c['original_source_file'])==c['original_source_sha256'] and all(r['result']['tokens']==c['tokens'] for r in original);assert m['group'] in next(g['selected_groups'] for g in oldgroups if g['language']==m['language']) and m['group'] not in roles[m['language']]['context_fit'];local=[]
    for arm,model in (('MATCHING_TRIGRAM',m['language']),('OTHER_LANGUAGE_TRIGRAM','EN' if m['language']=='LA' else 'LA')):
        g=G[model,c['rate']];unrest=None
        for mode in ('UNRESTRICTED','SUPPLIED_LENGTH'):
            L=None if mode=='UNRESTRICTED' else 120;result=g.parse(c['tokens']) if L is None else g.parse_length(c['tokens'],L);p=result['selected_plaintext'];oracle=numeric(book,c['tokens'],F(c['rate']),W[model],[m['truth'],p],L);count,mass,best,bc,(T,S)=oracle;assert (count,mass,best,bc,S)==(result['paths'],result['total_weight'],result['best_path_weight'],result['best_paths'],result['selected_stream_weight']);assert result['selected_stream_conditional_mass']==S/mass if count else result['selected_stream_conditional_mass'] is None;errors=distance(m['truth'],p or '');r=dict(case_index=i,case_id=c['case_id'],message_id=m['message_id'],language=m['language'],group=m['group'],kind=m['kind'],rate=c['rate'],arm=arm,candidate_model=model,mode=mode,supplied_length=L,result=serialize(result),known_truth_weight=serialize(T),known_truth_retained=T>0,decoded_length=len(p or ''),edit_errors=errors,exact=p==m['truth'],truth_vs_selected_stream_mass='truth_above' if T>S else 'selected_above' if S>T else 'tie')
            if mode=='UNRESTRICTED':unrest=r
            r.update(unrestricted_edit_errors=unrest['edit_errors'],unrestricted_exact=unrest['exact'],paired_improvement=errors<unrest['edit_errors'],paired_regression=errors>unrest['edit_errors']);rows.append(r);local.append(r);checks+=1
    assert local==load(O/'units'/f'{i:02d}.json');dump(O/'audit_progress.json',dict(cases=i+1,independent_numeric_records=checks,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>900:dump(O/'audit_incomplete.json',dict(cases=i+1,gates_not_scored=True));sys.exit(2)
groups=[]
for lang in ('LA','EN'):
    for kind in ('natural','shuffled'):
        for rate in ('0','0.03'):
            for arm in ('MATCHING_TRIGRAM','OTHER_LANGUAGE_TRIGRAM'):
                for mode in ('UNRESTRICTED','SUPPLIED_LENGTH'):
                    subset=[r for r in rows if(r['language'],r['kind'],r['rate'],r['arm'],r['mode'])==(lang,kind,rate,arm,mode)];assert len(subset)==4 and len({r['group'] for r in subset})==4;groups.append(dict(language=lang,kind=kind,rate=rate,arm=arm,mode=mode,messages=4,distinct_groups=4,characters=480,edit_errors=sum(r['edit_errors'] for r in subset),CER=sum(r['edit_errors'] for r in subset)/480,exact_messages=sum(r['exact'] for r in subset),decoded_characters=sum(r['decoded_length'] for r in subset),unrestricted_edit_errors=sum(r['unrestricted_edit_errors'] for r in subset),unrestricted_exact_messages=sum(r['unrestricted_exact'] for r in subset),improved_messages=sum(r['paired_improvement'] for r in subset),regressed_messages=sum(r['paired_regression'] for r in subset)))
assert groups==load(O/'strata.json');u=[r for r in groups if(r['kind'],r['rate'],r['arm'],r['mode'])==('natural','0.03','MATCHING_TRIGRAM','UNRESTRICTED')];f=[r for r in groups if(r['kind'],r['rate'],r['arm'],r['mode'])==('natural','0.03','MATCHING_TRIGRAM','SUPPLIED_LENGTH')];gates=dict(all_zero_exact=all(r['exact'] for r in rows if r['rate']=='0'),all_literal_truth_supported=all(r['known_truth_retained'] for r in rows),all_supplied_lengths_respected=all(r['decoded_length']==120 for r in rows if r['mode']=='SUPPLIED_LENGTH'),unrestricted_matching_natural_one_percent_each=all(r['edit_errors']*100<=480 for r in u),all_eight_supplied_length_matching_natural_exact=sum(r['exact_messages'] for r in f)==8,supplied_length_matching_errors_no_worse_each=all(r['edit_errors']<=r['unrestricted_edit_errors'] for r in f),supplied_length_matching_exact_count_no_worse_each=all(r['exact_messages']>=r['unrestricted_exact_messages'] for r in f));s=load(O/'summary.json');assert gates==s['gates'] and s['joint_broader_known_key_gate']==all(gates.values());assert checks==128 and rowchecks==1106;prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=69,independent_literal_forward_records=128,qualified_graph_lex_replays=128,independent_large_lex_extrema=False,normalized_rows=1106,source_streams_roles_groups_metrics_gates_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(s)
