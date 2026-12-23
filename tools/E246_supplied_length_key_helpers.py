from fractions import Fraction as F
from tools.E233_unknown_key_full_cipher_helpers import validate_request,uniform_first,initial_keys
from src.statistics.compiled_length_channel_key import CompiledLengthChannelKey
from src.statistics.alternating_channel_key import search

def validate(request,letters):
    if not isinstance(request,dict) or set(request)!={'request_id','book','streams','rate','lengths'}:raise ValueError('opaque original fields and supplied lengths only')
    L=request['lengths']
    if not isinstance(L,list) or len(L)!=4 or any(type(v)is not int or v<0 for v in L):raise ValueError('four literal nonnegative supplied lengths')
    base={k:v for k,v in request.items() if k!='lengths'};book,rate=validate_request(base,letters)
    return base,book,rate,tuple(L)

def possible(graph):
    return sorted({i for nodes in graph.length_nodes for position in nodes for choices in position.values() for edge in choices for i in edge[2]})

def solve(request,letters,weights,frequencies,common,cap=100):
    base,book,rate,L=validate(request,letters);first=uniform_first(base,letters);candidates={};support=None
    for model in ('LA','EN'):
        w=weights[model];g=CompiledLengthChannelKey(book,{p[0]:v for p,v in w.items() if len(p)==1},{p:v for p,v in w.items() if len(p)==2},rate,request['streams'],L,{p:v for p,v in w.items() if len(p)==3});starts=initial_keys(first,letters,frequencies[model],common);trials=[search(g,k,cap) for k in starts];best=max(t['score'] for t in trials);chosen=min((i for i,t in enumerate(trials) if t['score']==best),key=lambda i:(tuple(trials[i]['key']),i));key=trials[chosen]['key'];evaluation=g.evaluate(key,cache=False);ps=possible(g)
        if support is None:support=ps
        else:assert ps==support
        candidates[model]=dict(initial_keys=starts,restarts=trials,chosen_restart=chosen,selected_key=key,selected_score=best,selected_records=evaluation['records'],all_conditional_converged=all(t['conditional_converged'] is True for t in trials),conditional_proposals=sum(t['conditional_proposals'] for t in trials))
    best=max(v['selected_score'] for v in candidates.values());winners=sorted(m for m,v in candidates.items() if v['selected_score']==best);display=min(winners,key=lambda m:(tuple(candidates[m]['selected_key']),m))
    return dict(request_id=request['request_id'],supplied_lengths=list(L),uniform_first_base_reading=first,candidate_models=candidates,winning_models=winners,selected_model=winners[0] if len(winners)==1 else None,model_identity_ambiguous=len(winners)>1,display_model=display,selected_key=candidates[display]['selected_key'],selected_score=best,selected_records=candidates[display]['selected_records'],possible_basis_symbols=support,all_conditional_converged=all(v['all_conditional_converged'] for v in candidates.values()),conditional_proposals=sum(v['conditional_proposals'] for v in candidates.values()))
