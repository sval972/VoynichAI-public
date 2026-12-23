"""E050 deterministic packing lower bound and acyclic-retention upper bound."""
from collections import defaultdict
from src.statistics.exact_order import inspect_word,analyze_graph

def precedence(units):
 return sorted({(a,b) for i,a in enumerate(units) for b in units[i+1:] if a!=b})

def bounds(rows):
 if not rows or len({r['id'] for r in rows})!=len(rows):raise ValueError('Nonempty unique occurrences required')
 rows=sorted(rows,key=lambda r:r['id']);index={r['id']:r for r in rows};mandatory=[];eligible=[]
 for r in rows:
  (mandatory if inspect_word(r['units'])['impossible'] else eligible).append(r['id'])
 supports=defaultdict(list)
 for id in eligible:
  for a,b in precedence(index[id]['units']):supports[a,b].append(id)
 pairs=sorted({tuple(sorted((a,b))) for a,b in supports},key=lambda ab:(-min(len(supports[ab]),len(supports[ab[::-1]])),ab))
 consumed=set();certificates=[];processing=[]
 for a,b in pairs:
  left=[i for i in supports[a,b] if i not in consumed];right=[i for i in supports[b,a] if i not in consumed]
  processing.append(dict(a=a,b=b,initial_forward=len(supports[a,b]),initial_reverse=len(supports[b,a]),available_forward=len(left),available_reverse=len(right),paired=min(len(left),len(right))))
  for x,y in zip(left,right):
   assert x!=y and x not in consumed and y not in consumed;consumed.update([x,y]);certificates.append(dict(a=a,b=b,forward_id=x,reverse_id=y,forward_positions=[index[x]['units'].index(a),index[x]['units'].index(b)],reverse_positions=[index[y]['units'].index(b),index[y]['units'].index(a)]))
 vertices=sorted({u for r in rows for u in r['units']});groups=defaultdict(list)
 for id in eligible:groups[tuple(index[id]['units'])].append(id)
 order_groups=sorted(groups,key=lambda units:(-len(groups[units]),units));edges=set();retained=[];decisions=[]
 for units in order_groups:
  additions=set(precedence(units))-edges;trial=analyze_graph(vertices,edges|additions);accept=trial['feasible']
  decisions.append(dict(units=list(units),ids=groups[units],accepted=accept,edge_additions=[list(e) for e in sorted(additions)],rejection_cycles=trial['cycles'] if not accept else []))
  if accept:edges.update(additions);retained.extend(groups[units])
 final=analyze_graph(vertices,edges);assert final['feasible'];lower=len(mandatory)+len(certificates);upper=len(rows)-len(retained);assert lower<=upper
 return dict(tokens=len(rows),mandatory_ids=mandatory,eligible_tokens=len(eligible),pair_processing=processing,certificates=certificates,unpaired_ids=[i for i in eligible if i not in consumed],lower_bound=lower,upper_bound=upper,lower_fraction=lower/len(rows),upper_fraction=upper/len(rows),gap=upper-lower,upper_decisions=decisions,retained_ids=sorted(retained),exception_ids=sorted(set(index)-set(retained)),final_graph=final)
