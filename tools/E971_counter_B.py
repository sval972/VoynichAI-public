"""Independent exhaustive relation scans, no producer/dictionary decoder imports."""
def inspect_problem(value):
 if type(value)!=dict or sorted(value)!=['assignments','keys','namespaces','repetitions','version']or value['version']!='E971_NAMESPACE_PROBLEM_V1':raise ValueError('schema')
 spaces=value['namespaces'];words=value['keys'];times=value['repetitions'];letters='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz';digits='0123456789'
 for seq in [spaces,words]:
  if type(seq)!=list or len(seq)<1 or len(seq)>4:raise ValueError('dimensions')
  for i,label in enumerate(seq):
   if type(label)!=str or not 1<=len(label)<=16 or label[0]not in letters or any(c not in letters+digits for c in label)or label in seq[:i]:raise ValueError('literal label')
 if type(times)!=int or times<1 or times>4 or type(value['assignments'])!=list or len(value['assignments'])!=len(spaces)*len(words):raise ValueError('size')
 relation=value['assignments']
 for i,row in enumerate(relation):
  if type(row)!=dict or sorted(row)!=['entity_id','key','namespace']or type(row['namespace'])!=str or type(row['key'])!=str or row['namespace']not in spaces or row['key']not in words or type(row['entity_id'])!=int or row['entity_id']<0 or row['entity_id']>1000000:raise ValueError('relation row')
  for earlier in relation[:i]:
   if(row['namespace']==earlier['namespace']and row['key']==earlier['key'])or row['entity_id']==earlier['entity_id']:raise ValueError('nonfunctional or noninjective relation')
 ordered=[]
 for space in spaces:
  for word in words:
   matches=[row for row in relation if row['namespace']==space and row['key']==word]
   if len(matches)!=1:raise ValueError('Cartesian hole')
   for t in range(times):ordered.append(matches[0])
 modes=['known_context','erased_context','disjoint_erased','wrong_context'];out={}
 for mode in modes:
  answers=[];sizes=[];unique=right=wrong=0
  for query in ordered:
   context=query['namespace']
   if mode=='wrong_context':context=spaces[(spaces.index(context)+1)%len(spaces)]
   found=[]
   for row in relation:
    ok=(row['namespace']==context and row['key']==query['key'])if mode in ['known_context','wrong_context']else row['key']==query['key']if mode=='erased_context'else row['namespace']+'_'+row['key']==query['namespace']+'_'+query['key']
    if ok:found.append(row['entity_id'])
   found.sort();answers.append(found);sizes.append(len(found))
   if len(found)==1:
    unique+=1
    if found[0]==query['entity_id']:right+=1
    else:wrong+=1
  collision=0
  for i,row in enumerate(relation):
   for other in relation[i+1:]:
    same=(row['namespace']==other['namespace']and row['key']==other['key'])if mode in ['known_context','wrong_context','disjoint_erased']else row['key']==other['key']
    if same:collision+=1
  out[mode]={'candidate_entities':answers,'candidate_counts':sizes,'unique_events':unique,'correct_events':right,'wrong_unique_events':wrong,'address_collision_pairs':collision}
 overlaps=[]
 for i,space in enumerate(spaces):
  for other in spaces[i+1:]:
   aa=sorted(row['key']for row in relation if row['namespace']==space);bb=sorted(row['key']for row in relation if row['namespace']==other);inter=[x for x in aa if x in bb];union=sorted(aa+[x for x in bb if x not in aa]);disjoint_inter=[space+'_'+x for x in aa if space+'_'+x in[other+'_'+y for y in bb]]
   overlaps.append({'namespaces':[space,other],'shared_intersection':inter,'shared_union':union,'shared_Jaccard':[len(inter),len(union)],'disjoint_Jaccard':[len(disjoint_inter),len(aa)+len(bb)-len(disjoint_inter)]})
 total=len(ordered);ok=len(spaces)>1
 for size in out['erased_context']['candidate_counts']:ok=ok and size==len(spaces)
 ok=bool(ok and out['known_context']['correct_events']==total and out['erased_context']['unique_events']==0 and out['disjoint_erased']['correct_events']==total and out['wrong_context']['wrong_unique_events']==total)
 for row in overlaps:ok=ok and row['shared_Jaccard'][0]==row['shared_Jaccard'][1]and row['disjoint_Jaccard'][0]==0
 return {'namespace_count':len(spaces),'local_key_count':len(words),'repetitions':times,'entity_count':len(relation),'event_count':total,'event_entity_ids':[x['entity_id']for x in ordered],'conditions':out,'vocabulary_overlap':overlaps,'prediction_pass':ok,'context_is_supplied_constructed_truth':True,'no_native_or_human_retrieval_measurement':True}
