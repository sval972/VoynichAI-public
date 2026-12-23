"""Guarded IO for two sequential development questions."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mo_scope import *
from fractions import Fraction as F
from statistics import mean
import itertools,math
D=s.ROOT/'reports/recurring'
def put(k,x):
    b=src.encode(x)
    with (D/(k+'.json')).open('xb') as h:h.write(b)
    assert b==(D/(k+'.json')).read_bytes()
def get(k):return json.loads((D/(k+'.json')).read_bytes())
def start(k):(D/(k+'.start')).touch(exist_ok=False)
def check(k):
    for path,h in get(k).items():assert hashlib.sha256((s.ROOT/path).read_bytes()).hexdigest()==h
def group(L,fn):
    G=defaultdict(list)
    for x in L:G[fn(x)].append(x)
    return G
def Wilson(k,n):
    z=1.959964;p=k/n
    return [(p+z*z/(2*n)+i*z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n) for i in [-1,1]]
def gates(C,plant,n):
    res={}
    for tag in [*W,'joint']:
        res[tag]=[]
        for j in range(3):
            V=[[C[w][i][j] for w in (W if tag=='joint' else [tag])] for i in range(n)]
            k=sum(all(t['ok'] for t in u) for u in V)
            res[tag].append(dict(k=k,interval=Wilson(k,n),fail=[sum(any(not t['gates'][a] for t in u) for u in V) for a in range(len(V[0][0]['gates']))]))
    return dict(values=res,passed=all(t['k']>=n*4//5 if j==plant else t['k']<=n//20 for v in res.values() for j,t in enumerate(v)))
