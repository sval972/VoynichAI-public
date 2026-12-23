from fractions import Fraction as F
from collections import Counter
from src.statistics.reading_graph import checked_book
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph
from src.statistics.compiled_channel_key import CompiledChannelKey
from src.statistics.alternating_channel_key import search

def validate_request(request,letters):
    if not isinstance(request,dict) or set(request)!={'request_id','book','streams','rate'}:raise ValueError('opaque id/book/streams/rate only')
    if not isinstance(request['request_id'],str) or not request['request_id']:raise ValueError('opaque literal id')
    if request['rate'] not in ('0','0.03'):raise ValueError('supplied zero or3percent channelrate')
    book=checked_book(request['book']);alphabet=sorted(set(''.join(p for values in book.values() for p in values)))
    if alphabet!=list(letters) or any(len(p) not in (1,2) for values in book.values() for p in values):raise ValueError('complete declared alphabet/one-two components')
    streams=request['streams']
    if not isinstance(streams,list) or len(streams)!=4 or any(not isinstance(s,list) or not s or any(not isinstance(t,str) or not t for t in s) for s in streams):raise ValueError('four nonempty literal token lists')
    return book,F(0) if request['rate']=='0' else F(3,100)

def uniform_first(request,letters):
    book,rate=validate_request(request,letters);start={a:F(1) for a in letters};pair={(a,b):F(1) for a in letters for b in letters}
    g=SparseTrigramChannelGraph(book,start,pair,rate);r=g.parse(request['streams'][0])
    if not r['paths']:raise ValueError('first message has no positive channel reading')
    return r['selected_plaintext']

def initial_keys(base_reading,letters,frequencies,common):
    K=len(letters)
    if len(common)!=3 or any(not isinstance(k,list) or any(type(v)is not int for v in k) or sorted(k)!=list(range(K)) for k in common):raise ValueError('three complete common literal starts')
    if not isinstance(frequencies,(tuple,list)) or len(frequencies)!=K or any(type(v)is not int or v<0 for v in frequencies):raise ValueError('fixed complete nonnegative literal frequencies')
    if not isinstance(base_reading,str) or any(a not in letters for a in base_reading):raise ValueError('literal base reading')
    counts=Counter(base_reading);left=sorted(range(K),key=lambda i:(-counts[letters[i]],i));right=sorted(range(K),key=lambda i:(-frequencies[i],i));key=[None]*K
    for a,b in zip(left,right):key[a]=b
    return [key]+[list(k) for k in common]

def possible_symbols(graph):
    symbols=set()
    for c in graph.compiled:
        finish=[False]*(c['n']+1);finish[-1]=True
        for i in range(c['n']-1,-1,-1):finish[i]=any(finish[end] for edges in c['nodes'][i].values() for end,plain,pidx,ch,last,f in edges)
        for i in range(c['n']):
            if c['reach'][i]:
                for edges in c['nodes'][i].values():
                    for end,plain,pidx,ch,last,f in edges:
                        if finish[end]:symbols.update(pidx)
    return sorted(symbols)

def solve(request,letters,weights,frequencies,common,cap=100):
    book,rate=validate_request(request,letters);first=uniform_first(request,letters);candidates={};possible=None
    for model in ('LA','EN'):
        w=weights[model];start={p[0]:v for p,v in w.items() if len(p)==1};pair={p:v for p,v in w.items() if len(p)==2};tri={p:v for p,v in w.items() if len(p)==3};g=CompiledChannelKey(book,start,pair,rate,request['streams'],tri)
        starts=initial_keys(first,letters,frequencies[model],common);trials=[search(g,k,cap) for k in starts];best=max(t['score'] for t in trials);chosen=min((i for i,t in enumerate(trials) if t['score']==best),key=lambda i:(tuple(trials[i]['key']),i));key=trials[chosen]['key'];record=g.evaluate(key,cache=False)
        symbolset=possible_symbols(g)
        if possible is None:possible=symbolset
        else:assert possible==symbolset
        candidates[model]=dict(initial_keys=starts,restarts=trials,chosen_restart=chosen,selected_key=key,selected_score=best,selected_records=record['records'],all_conditional_converged=all(t['conditional_converged'] is True for t in trials),conditional_proposals=sum(t['conditional_proposals'] for t in trials))
    best=max(v['selected_score'] for v in candidates.values());winners=sorted(k for k,v in candidates.items() if v['selected_score']==best);display=min(winners,key=lambda m:(tuple(candidates[m]['selected_key']),m))
    return dict(request_id=request['request_id'],uniform_first_base_reading=first,candidate_models=candidates,winning_models=winners,selected_model=winners[0] if len(winners)==1 else None,model_identity_ambiguous=len(winners)>1,display_model=display,selected_key=candidates[display]['selected_key'],selected_score=best,selected_records=candidates[display]['selected_records'],possible_basis_symbols=possible,all_conditional_converged=all(v['all_conditional_converged'] for v in candidates.values()),conditional_proposals=sum(v['conditional_proposals'] for v in candidates.values()))
