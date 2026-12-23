"""Exact monotone best-path alternation, conditional swaps only; not global search."""
from fractions import Fraction as F
from math import comb
from src.statistics.exact_ngram_key import ExactNgramKey,count_streams

def latent_state(graph,key,evaluation):
    key=graph.key(key);score=evaluation['best_path_product']
    if not evaluation['joint_paths']:
        return dict(key=list(key),score=score,selected_plaintexts=[r['selected_plaintext'] for r in evaluation['records']],base_streams=None,context_score=None,channel_factor=None)
    inverse=[None]*graph.K
    for a,b in enumerate(key):inverse[b]=a
    texts=[r['selected_plaintext'] for r in evaluation['records']];streams=[[inverse[graph.index[a]] for a in text] for text in texts]
    model=ExactNgramKey(count_streams(streams,graph.K,graph.order),graph.weights,graph.K,graph.order);context=model.score(key)
    assert score>0 and context>0
    return dict(key=list(key),score=score,selected_plaintexts=texts,base_streams=streams,context_score=context,channel_factor=score/context)

def search(graph,initial,cap=20):
    key=graph.key(initial)
    if type(cap)is not int or cap<0:raise ValueError('literal nonnegative cap')
    evaluation=graph.evaluate(key,cache=False);point=latent_state(graph,key,evaluation)
    point.update(pair=None,previous_fixed_ratio=None if not point['score'] else F(1),previous_frozen_candidate_score=None,full_score_ratio=None,reparse_gain=None)
    trajectory=[point];seen={key};proposals=0
    for step in range(cap+1):
        if not evaluation['joint_paths']:
            return dict(key=list(key),score=point['score'],trajectory=trajectory,conditional_converged=None,stop_reason='unreadable',zero_unreadable=True,conditional_proposals=proposals,objective='best_path_product')
        model=ExactNgramKey(count_streams(point['base_streams'],graph.K,graph.order),graph.weights,graph.K,graph.order);pair,ratio=model.best_swap(key);proposals+=comb(graph.K,2)
        if pair is None:
            return dict(key=list(key),score=point['score'],trajectory=trajectory,conditional_converged=True,stop_reason='conditional_optimum',zero_unreadable=False,conditional_proposals=proposals,objective='best_path_product')
        if step==cap:
            return dict(key=list(key),score=point['score'],trajectory=trajectory,conditional_converged=False,stop_reason='cap',zero_unreadable=False,conditional_proposals=proposals,objective='best_path_product')
        new=list(key);a,b=pair;new[a],new[b]=new[b],new[a];new=tuple(new);assert new not in seen;seen.add(new)
        old=point;key=new;evaluation=graph.evaluate(key,cache=False);point=latent_state(graph,key,evaluation);frozen=old['score']*ratio
        assert point['score']>=frozen>old['score']
        point.update(pair=list(pair),previous_fixed_ratio=ratio,previous_frozen_candidate_score=frozen,full_score_ratio=point['score']/old['score'],reparse_gain=point['score']/frozen);trajectory.append(point)
    raise AssertionError('finite loop must stop')
