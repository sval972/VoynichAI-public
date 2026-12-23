from itertools import combinations
from fractions import Fraction as F
from src.statistics.compiled_channel_key import CompiledChannelKey

def moves(K):
    if type(K)is not int or K<2:raise ValueError('literal alphabet size >=2')
    out=[dict(kind='swap',indices=list(p),rotation=0) for p in combinations(range(K),2)]
    out.extend(dict(kind='cycle',indices=list(p),rotation=r) for p in combinations(range(K),3) for r in (1,2))
    return out

def apply(key,move):
    if not isinstance(key,(list,tuple)) or any(type(v)is not int for v in key) or sorted(key)!=list(range(len(key))):raise ValueError('complete literal index permutation')
    i=move['indices'];out=list(key)
    if move['kind']=='swap':a,b=i;out[a],out[b]=out[b],out[a]
    elif move['kind']=='cycle':
        a,b,c=i
        if move['rotation']==1:out[a],out[b],out[c]=out[b],out[c],out[a]
        elif move['rotation']==2:out[a],out[b],out[c]=out[c],out[a],out[b]
        else:raise ValueError('cycle rotation1/2')
    else:raise ValueError('registered move kind')
    return out

def partial(key,move):
    out=list(key)
    for i in move['indices']:out[i]=None
    return out

def prunable(upper,incumbent):return upper<=incumbent

def winner(rows,baseline):
    improving=[r for r in rows if r['full_score'] is not None and F(*r['full_score'])>baseline]
    if not improving:return None
    return min(improving,key=lambda r:(-F(*r['full_score']),tuple(r['key']),r['move_index']))

def graph(case,letters,export):
    w={tuple(letters[i] for i in z['term']):F(*z['weight']) for z in export[case['model']]['3']}
    start={p[0]:v for p,v in w.items() if len(p)==1};pair={p:v for p,v in w.items() if len(p)==2};tri={p:v for p,v in w.items() if len(p)==3}
    return CompiledChannelKey(case['book'],start,pair,F(3,100),case['streams'],tri)
