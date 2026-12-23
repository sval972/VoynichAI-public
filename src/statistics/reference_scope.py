"""E016 grouping of fixed observed edges under declared reference scopes."""
from collections import Counter
from src.statistics.edge_coupling import mutual_information,count_rows,summarize
from src.statistics.window_benchmark import digest
from src.statistics.development_models import seeded
SCOPES=['WINDOW','SEGMENT','GROUP','POOLED']

def groups(chosen,scope):
 if scope not in SCOPES:raise ValueError('Unknown scope')
 grouped={}
 for i,w in enumerate(chosen):
  key=(str(i),) if scope=='WINDOW' else ((w['group_id'],w['segment_id']) if scope=='SEGMENT' else ((w['group_id'],) if scope=='GROUP' else ('all',)))
  grouped.setdefault(key,[]).extend(range(3*i,3*i+3))
 return [{'key':list(k),'indices':v} for k,v in grouped.items()]

def edge_columns(unitwindows):
 return ([w[i][-1] for w in unitwindows for i in range(3)],[w[i+1][0] for w in unitwindows for i in range(3)])

def joint(left,right,grouped,rng=None):
 assert len(left)==len(right);result=Counter()
 for group in grouped:
  indices=group['indices'];values=[right[i] for i in indices]
  if rng is not None:rng.shuffle(values)
  result.update((left[i],b) for i,b in zip(indices,values))
 assert sum(result.values())==len(left)
 return result

def group_summary(grouped):
 sizes=[len(g['indices']) for g in grouped]
 return {'groups':len(sizes),'minimum_edges':min(sizes),'maximum_edges':max(sizes),'mean_edges':sum(sizes)/len(sizes),'size_distribution':dict(sorted(Counter(sizes).items()))}

def references(left,right,grouped,scope,budget,sample):
 raw=mutual_information(joint(left,right,grouped));rows=[]
 for rep in range(100):
  c=joint(left,right,grouped,seeded('E016-right-edge-v1',scope,budget,sample,rep));rows.append({'reference':rep,'mi_bits':mutual_information(c),'joint_counts_sha256':digest(count_rows(c))})
 return summarize(raw,[r['mi_bits'] for r in rows]),rows
