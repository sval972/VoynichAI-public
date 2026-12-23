from fractions import Fraction as F
from itertools import product
from tools.run_E211_context_graph import queries,profiles
from src.statistics.iid_emission_channel_graph import IIDEmissionChannelGraph
BOOK={'x':['a','b'],'y':['b'],'xx':['aa','b'],'xy':['ab']}
EM={('x','a'):F(1),('x','b'):F(1,2),('y','b'):F(1,3),('xx','b'):F(1,6),('xx','aa'):F(1),('xy','ab'):F(1)}

def models():
    out=[]
    for name,start,pair in profiles():
        tri={p:(F(1) if name=='uniform' else F((sum((i+1)*(ord(a)-97) for i,a in enumerate(p))%5)+1,3) if name=='a_favored' else F(3,(sum((i+1)*(ord(a)-97) for i,a in enumerate(p))%5)+1)) for p in product('ab',repeat=3)}
        for order in (2,3):out.append((name,order,start,pair,None if order==2 else tri))
    return out

def graph(model,rate,enabled,emission_enabled):
    name,order,start,pair,tri=model
    return IIDEmissionChannelGraph(BOOK,start,pair,rate,tri,enabled=enabled,emissions=EM,emission_enabled=emission_enabled)
