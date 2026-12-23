"""Indexed-address constructive countermodel; no native data or B imports."""
import re
def inspect_problem(p):
 if type(p)is not dict or set(p)!={'version','namespaces','keys','repetitions','assignments'}or p['version']!='E971_NAMESPACE_PROBLEM_V1':raise ValueError('root')
 ns,ks,repeat=p['namespaces'],p['keys'],p['repetitions']
 for labels in [ns,ks]:
  if type(labels)is not list or not 1<=len(labels)<=4 or any(type(x)is not str or re.fullmatch('[A-Za-z][A-Za-z0-9]{0,15}',x)is None for x in labels)or len(set(labels))!=len(labels):raise ValueError('labels')
 if type(repeat)is not int or not 1<=repeat<=4 or type(p['assignments'])is not list or len(p['assignments'])!=len(ns)*len(ks):raise ValueError('count')
 table={};ids=set()
 for row in p['assignments']:
  if type(row)is not dict or set(row)!={'namespace','key','entity_id'}or type(row['namespace'])is not str or type(row['key'])is not str or row['namespace']not in ns or row['key']not in ks or type(row['entity_id'])is not int or not 0<=row['entity_id']<=10**6:raise ValueError('row')
  pair=(row['namespace'],row['key']);eid=row['entity_id']
  if pair in table or eid in ids:raise ValueError('pair or entity collision')
  table[pair]=eid;ids.add(eid)
 if set(table)!={(n,k)for n in ns for k in ks}:raise ValueError('Cartesian coverage')
 events=[(n,k,table[n,k])for n in ns for k in ks for _ in range(repeat)]
 addresses={mode:{}for mode in ['known_context','erased_context','disjoint_erased','wrong_context']}
 for (n,k),eid in table.items():
  for mode,address in [('known_context',(n,k)),('erased_context',k),('disjoint_erased',n+'_'+k),('wrong_context',(n,k))]:addresses[mode].setdefault(address,[]).append(eid)
 conditions={}
 for mode,index in addresses.items():
  candidates=[]
  for n,k,eid in events:
   address=(n,k)if mode=='known_context'else k if mode=='erased_context'else n+'_'+k if mode=='disjoint_erased'else(ns[(ns.index(n)+1)%len(ns)],k)
   candidates.append(sorted(index[address]))
  unique=sum(len(c)==1 for c in candidates);correct=sum(c==[e[2]]for c,e in zip(candidates,events));wrong=sum(len(c)==1 and c[0]!=e[2]for c,e in zip(candidates,events));collisions=sum(len(v)*(len(v)-1)//2 for v in index.values())
  conditions[mode]=dict(candidate_entities=candidates,candidate_counts=list(map(len,candidates)),unique_events=unique,correct_events=correct,wrong_unique_events=wrong,address_collision_pairs=collisions)
 overlap=[]
 for i,n in enumerate(ns):
  for other in ns[i+1:]:
   a={k for x,k in table if x==n};b={k for x,k in table if x==other};da={n+'_'+k for k in a};db={other+'_'+k for k in b}
   overlap.append(dict(namespaces=[n,other],shared_intersection=sorted(a&b),shared_union=sorted(a|b),shared_Jaccard=[len(a&b),len(a|b)],disjoint_Jaccard=[len(da&db),len(da|db)]))
 E=len(events);N=len(ns);C=conditions;pred=N>=2 and C['known_context']['correct_events']==E and all(x==N for x in C['erased_context']['candidate_counts'])and C['erased_context']['unique_events']==0 and C['disjoint_erased']['correct_events']==E and C['wrong_context']['wrong_unique_events']==E and all(x['shared_Jaccard'][0]==x['shared_Jaccard'][1]and x['disjoint_Jaccard'][0]==0 for x in overlap)
 return dict(namespace_count=N,local_key_count=len(ks),repetitions=repeat,entity_count=len(table),event_count=E,event_entity_ids=[e[2]for e in events],conditions=conditions,vocabulary_overlap=overlap,prediction_pass=pred,context_is_supplied_constructed_truth=True,no_native_or_human_retrieval_measurement=True)
