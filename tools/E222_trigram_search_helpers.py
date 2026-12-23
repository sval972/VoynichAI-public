"""Opaque request-only E222 key search; no audit truth input."""
from fractions import Fraction as F
from tools.E218_hidden_key_helpers import validate_request
from src.statistics.exact_ngram_key import ExactNgramKey,count_streams

def models(export):
    if set(export)!={'LA','EN'}:raise ValueError('fixed model languages')
    out={}
    for lang in ('LA','EN'):
        table=export[lang]['3']
        if not isinstance(table,list):raise ValueError('complete exported weights')
        weights={tuple(z['term']):F(*z['weight']) for z in table}
        if len(weights)!=len(table):raise ValueError('duplicate weights')
        ExactNgramKey({},weights,23,3)
        out[lang]=weights
    return out

def solve(request,weights,starts,cap=100):
    validate_request(request)
    if not isinstance(starts,list) or len(starts)!=4:raise ValueError('exact four starts')
    graph=ExactNgramKey(count_streams([request['symbols']],23,3),weights,23,3)
    trials=[graph.search(k,cap) for k in starts];best=max(z['score'] for z in trials)
    chosen=min((i for i,z in enumerate(trials) if z['score']==best),key=lambda i:(tuple(trials[i]['key']),i))
    return dict(request_id=request['request_id'],initial_keys=starts,restarts=trials,chosen_restart=chosen,selected_key=trials[chosen]['key'],selected_score=best,all_restarts_converged=all(z['converged'] for z in trials),proposal_evaluations=sum(len(z['trajectory'])*253 for z in trials),score_scope='fixed-length supplied-language trigram; supplied artificial family/structure, not native translation')
