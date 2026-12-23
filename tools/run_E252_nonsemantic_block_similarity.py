from pathlib import Path
from itertools import combinations
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from src.statistics.block_similarity_controls import counts,weights,reduced_coordinates,cosine_matrix
O=Path('results/E252/v1');reg=load('data/metadata/E252_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'packets.json').exists();docs=[list('aaaabbc') for _ in range(4)]+[list('dddeef') for _ in range(4)];v=list('abcdef');other=[list(reversed(d)) for d in docs];x=counts(docs,v);dump(O/'packets.json',dict(documents=docs,reversed_documents=other,vocabulary=v,generation='four repeated A templates, four repeated B templates; no assigned meanings'))
rows=[]
for m in ('TF','TFIDF','LE'):
    w=weights(x,m)
    for k in (1,2,6):
        z,s=reduced_coordinates(w,k);c=cosine_matrix(z);r,_=reduced_coordinates(weights(counts(other,v),m),k);rename,_=reduced_coordinates(w[:,::-1],k);rows.append(dict(method=m,rank=k,weighted_counts=w.tolist(),spectrum=s.tolist(),coordinate_gram=(z@z.T).tolist(),cosines=c,reversed_cosines=cosine_matrix(r),renamed_cosines=cosine_matrix(rename)))
dump(O/'spaces.json',rows);null=[]
for pos in combinations(range(8),4):
    b=[int(i in pos) for i in range(8)];same=sum(a==c for a,c in zip(b,b[1:]));null.append(dict(template_labels=b,equal_adjacent=same,statistic=serialize(F(same,7)),labelled_multiplicity=576))
assert len(null)==70;obs=F(6,7);mean=sum((F(*r['statistic']) for r in null),F(0))/70;tail=F(sum(F(*r['statistic'])>=obs for r in null),70);dump(O/'permutation_null.json',dict(patterns=null,observed=serialize(obs),mean=serialize(mean),inclusive_upper_tail=serialize(tail),labelled_orders=40320));dump(O/'execution.json',dict(seconds=time.perf_counter()-begin,no_native_or_semantic_meaning=True));print(dict(status='generated',spaces=len(rows),patterns=len(null)))
