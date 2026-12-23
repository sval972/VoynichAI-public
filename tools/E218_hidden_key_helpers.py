"""Request-only key search. Truth ledgers are absent from this interface."""
from fractions import Fraction as F
from collections import Counter
from hashlib import sha256
import random
from src.statistics.exact_bigram_key import ExactBigramKey,count_streams
K=23

def seed(s):return int(sha256(s.encode('utf-8')).hexdigest(),16)

def validate_request(request):
 if not isinstance(request,dict) or set(request)!={'request_id','language','symbols'}:raise ValueError('request-only fields')
 if not isinstance(request['request_id'],str) or len(request['request_id'])!=24 or any(c not in '0123456789abcdef' for c in request['request_id']):raise ValueError('opaque request ID')
 if request['language'] not in ('LA','EN'):raise ValueError('supplied source language')
 if not isinstance(request['symbols'],list) or not request['symbols'] or any(type(i)is not int or not 0<=i<K for i in request['symbols']):raise ValueError('literal nonempty symbol stream')
 return request

def initial_keys(request,fit_frequencies):
 validate_request(request)
 if len(fit_frequencies)!=K or any(type(v)is not int or v<0 for v in fit_frequencies):raise ValueError('fixed fitting frequencies')
 counts=Counter(request['symbols']);cipher=sorted(range(K),key=lambda i:(-counts[i],i));plain=sorted(range(K),key=lambda i:(-fit_frequencies[i],i));key=[None]*K
 for i,j in zip(cipher,plain):key[i]=j
 keys=[key]
 for n in range(1,4):
  k=list(range(K));random.Random(seed('E218_start|'+request['request_id']+'|'+str(n))).shuffle(k);keys.append(k)
 return keys

def solve(request,start,transition,starts,cap=100):
 validate_request(request)
 if len(starts)!=4:raise ValueError('exact four shared starts')
 graph=ExactBigramKey(count_streams([request['symbols']],K),start,transition)
 trials=[graph.search(key,cap) for key in starts];best=max(z['score'] for z in trials);chosen=min((i for i,z in enumerate(trials) if z['score']==best),key=lambda i:(tuple(trials[i]['key']),i))
 return dict(request_id=request['request_id'],initial_keys=starts,restarts=trials,chosen_restart=chosen,selected_key=trials[chosen]['key'],selected_score=best,all_restarts_converged=all(z['converged'] for z in trials),proposal_evaluations=sum((len(z['trajectory']))*253 for z in trials),score_scope='fixed-length artificial character-bigram model, supplied family/structure/language; not native translation')

def models(export,letters):
 if len(letters)!=K or len(set(letters))!=K:raise ValueError('23 canonical labels')
 return {lang:([F(*export[lang+'_bigram']['start'][a]) for a in letters],[[F(*export[lang+'_bigram']['transition'][a+b]) for b in letters] for a in letters]) for lang in ('LA','EN')}