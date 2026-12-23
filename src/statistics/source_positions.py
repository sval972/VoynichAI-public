"""Length-only E090 positions; retain empty and overlapping selections."""
from itertools import combinations

def intervals(n,quota):
 if n<0 or quota<=0:raise ValueError('Invalid size')
 w=min(n,quota);starts={'PREFIX':0,'MIDDLE':(n-w)//2,'TAIL':n-w};ranges={k:[a,a+w] for k,a in starts.items()}
 overlap={a+'|'+b:max(0,min(ranges[a][1],ranges[b][1])-max(ranges[a][0],ranges[b][0])) for a,b in combinations(ranges,2)}
 covered=set(i for a,b in ranges.values() for i in range(a,b));return dict(n=n,quota=quota,width=w,intervals=ranges,pairwise_overlap=overlap,unique_selected=len(covered),shortage=quota-w)
