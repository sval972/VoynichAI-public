"""Closed two-profile artificial benchmark. Source language absent from requests."""
from hashlib import sha256
from collections import Counter
from fractions import Fraction as F
import random
from src.statistics.exact_ngram_key import ExactNgramKey,count_streams

def validate_request(r):
    if not isinstance(r,dict) or set(r)!={'request_id','streams'}:raise ValueError('source language/truth forbidden')
    if not isinstance(r['request_id'],str) or len(r['request_id'])!=24 or any(c not in '0123456789abcdef' for c in r['request_id']):raise ValueError('opaque ID')
    if not isinstance(r['streams'],list) or len(r['streams'])!=4 or any(not isinstance(s,list) or len(s)!=120 or any(type(v)is not int or not 0<=v<23 for v in s) for s in r['streams']):raise ValueError('four separate literal120streams')
    return r

def initial_keys(request,frequencies,common_random):
    validate_request(request)
    if not isinstance(frequencies,(list,tuple)) or len(frequencies)!=23 or any(type(v)is not int or v<0 for v in frequencies):raise ValueError('candidate-model fitting frequencies')
    if not isinstance(common_random,list) or len(common_random)!=3 or any(not isinstance(k,list) or len(k)!=23 or any(type(v)is not int for v in k) or set(k)!=set(range(23)) for k in common_random):raise ValueError('three shared baseline random permutations')
    c=Counter(request['streams'][0]);left=sorted(range(23),key=lambda i:(-c[i],i));right=sorted(range(23),key=lambda i:(-frequencies[i],i));key=[None]*23
    for a,b in zip(left,right):key[a]=b
    return [key]+[list(k) for k in common_random]

def solve(request,weights,frequencies,common_random,cap=100):
    validate_request(request)
    if set(weights)!={'LA','EN'} or set(frequencies)!={'LA','EN'}:raise ValueError('two candidate profiles only')
    arms={}
    for model in ('LA','EN'):
        starts=initial_keys(request,frequencies[model],common_random);g=ExactNgramKey(count_streams(request['streams'],23,3),weights[model],23,3);trials=[g.search(k,cap) for k in starts];best=max(t['score'] for t in trials);chosen=min((j for j,t in enumerate(trials) if t['score']==best),key=lambda j:(tuple(trials[j]['key']),j))
        arms[model]=dict(initial_keys=starts,restarts=trials,chosen_restart=chosen,selected_key=trials[chosen]['key'],selected_score=best,all_restarts_converged=all(t['converged'] for t in trials),proposal_evaluations=sum(len(t['trajectory'])*253 for t in trials))
    best=max(t['selected_score'] for t in arms.values());winning=sorted(m for m in arms if arms[m]['selected_score']==best);display=min(winning,key=lambda m:(tuple(arms[m]['selected_key']),m))
    return dict(request_id=request['request_id'],candidate_models=arms,winning_models=winning,selected_model=winning[0] if len(winning)==1 else None,model_identity_ambiguous=len(winning)>1,display_model=display,selected_key=arms[display]['selected_key'],selected_score=best,all_restarts_converged=all(t['all_restarts_converged'] for t in arms.values()),proposal_evaluations=sum(t['proposal_evaluations'] for t in arms.values()),scope='closed two-profile supplied-family/component/alphabet benchmark; no arbitrary-language identification or nonsemantic rejection')
