"""Fixed shared-key controls: request-only solver, explicit separate streams."""
from fractions import Fraction as F
from hashlib import sha256
from collections import Counter
import random
from src.statistics.exact_ngram_key import ExactNgramKey,count_streams

def seed(s):return int(sha256(s.encode()).hexdigest(),16)

def hidden_key(lang,rep):
    if lang not in ('LA','EN') or type(rep)is not int or not 0<=rep<4:raise ValueError('fixed key role')
    perm=list(range(23));random.Random(seed(f'E223_hidden|{lang}|{rep}')).shuffle(perm);inverse=[None]*23
    for a,b in enumerate(perm):inverse[b]=a
    return perm,inverse

def validate_request(r):
    if not isinstance(r,dict) or set(r)!={'request_id','language','streams'}:raise ValueError('opaque request fields')
    if not isinstance(r['request_id'],str) or len(r['request_id'])!=24 or any(c not in '0123456789abcdef' for c in r['request_id']):raise ValueError('opaque ID')
    if r['language'] not in ('LA','EN') or not isinstance(r['streams'],list) or len(r['streams'])not in (1,4):raise ValueError('source/stream count')
    if any(not isinstance(s,list) or len(s)!=120 or any(type(v)is not int or not 0<=v<23 for v in s) for s in r['streams']):raise ValueError('complete literal120streams')
    return r

def initial_keys(short,lang,rep,frequencies):
    if not isinstance(short,list) or len(short)!=120 or any(type(v)is not int or not 0<=v<23 for v in short):raise ValueError('short only')
    if lang not in ('LA','EN') or type(rep)is not int or not 0<=rep<4 or len(frequencies)!=23 or any(type(v)is not int or v<0 for v in frequencies):raise ValueError('fixed fitting role')
    c=Counter(short);left=sorted(range(23),key=lambda i:(-c[i],i));right=sorted(range(23),key=lambda i:(-frequencies[i],i));key=[None]*23
    for a,b in zip(left,right):key[a]=b
    out=[key]
    for n in range(1,4):
        k=list(range(23));random.Random(seed(f'E223_start|{lang}|{rep}|{n}')).shuffle(k);out.append(k)
    return out

def solve(request,weights,starts,cap=100):
    validate_request(request)
    if not isinstance(starts,list) or len(starts)!=4:raise ValueError('four starts')
    graph=ExactNgramKey(count_streams(request['streams'],23,3),weights,23,3);trials=[graph.search(k,cap) for k in starts];best=max(z['score'] for z in trials)
    chosen=min((j for j,t in enumerate(trials) if t['score']==best),key=lambda j:(tuple(trials[j]['key']),j))
    return dict(request_id=request['request_id'],initial_keys=starts,restarts=trials,chosen_restart=chosen,selected_key=trials[chosen]['key'],selected_score=best,all_restarts_converged=all(z['converged'] for z in trials),proposal_evaluations=sum(len(z['trajectory'])*253 for z in trials),score_scope='separate-stream supplied-language trigram, supplied artificial family/structure; no native reading')
