"""Frozen finite-rule path invariants; source-only, no fitted repair model."""
def protected_runs(word,counts,word_index):
    runs=[];start=None
    for i in range(len(word)+1):
        protected=i<len(word) and counts[i]==0
        if protected and start is None:start=i
        if not protected and start is not None:
            runs.append(dict(word_index=word_index,start=start,end=i,units=word[start:i]));start=None
    return runs

def embed_runs(surface,runs):
    cursor=0;placements=[]
    for run in runs:
        at=surface.find(run['units'],cursor)
        if at<0:return dict(compatible=False,vacuous=not runs,placements=placements,first_unmatched_run=dict(run))
        placements.append(dict(word_index=run['word_index'],source_start=run['start'],source_end=run['end'],surface_start=at,surface_end=at+len(run['units'])))
        cursor=at+len(run['units'])
    return dict(compatible=True,vacuous=not runs,placements=placements,first_unmatched_run=None)

def source_invariants(words,rules,max_nodes=10000,max_arcs=100000):
    words=tuple(words);rules=[dict(id='ID',u='',v='',w='')]+[dict(r) for r in rules]
    if not words or any(not isinstance(w,str) or not w for w in words):raise ValueError('Nonempty word units required')
    if len({r['id'] for r in rules})!=len(rules) or any(not r['u'] or not r['w'] for r in rules[1:]):raise ValueError('Invalid labelled positive rules')
    if any(type(n) is not int or n<0 for n in (max_nodes,max_arcs)):raise ValueError('Invalid graph cap')
    nodes=0;arc_count=0
    def censored(reason):return dict(status='CENSORED',reason=reason,path_count=None,nodes=nodes,arcs=arc_count,words=None,runs=None,mandatory_first_prefix=None)
    if max_nodes==0:return censored('NODE_CAP')
    forward=[{'':1}];arcs=[];nodes=1
    for j,z in enumerate(words):
        next_counts={};local=[]
        for prefix,count in forward[-1].items():
            if not z.startswith(prefix):continue
            for r in rules:
                if len(prefix)+len(r['u'])>len(z) or (r['u'] and not z.endswith(r['u'])):continue
                if j==len(words)-1 and r['v']:continue
                if j<len(words)-1 and not words[j+1].startswith(r['v']):continue
                if r['v'] not in next_counts:
                    if nodes>=max_nodes:return censored('NODE_CAP')
                    nodes+=1;next_counts[r['v']]=0
                if arc_count>=max_arcs:return censored('ARC_CAP')
                arc_count+=1;next_counts[r['v']]+=count
                end=len(z)-len(r['u']) if r['u'] else len(z)
                local.append(dict(from_prefix=prefix,to_prefix=r['v'],rule_id=r['id'],middle_start=len(prefix),middle_end=end,emission=z[len(prefix):end]+r['w']))
        forward.append(next_counts);arcs.append(local)
    backward=[{} for _ in forward];backward[-1]={'':1}
    for j in range(len(words)-1,-1,-1):
        for a in arcs[j]:backward[j][a['from_prefix']]=backward[j].get(a['from_prefix'],0)+backward[j+1].get(a['to_prefix'],0)
    total=forward[-1].get('',0);assert total==backward[0].get('',0)
    result_words=[];all_runs=[];feasible=0
    for j,z in enumerate(words):
        consumption=[0]*len(z);through=0
        for a in arcs[j]:
            count=forward[j][a['from_prefix']]*backward[j+1].get(a['to_prefix'],0);a['paths_through']=str(count)
            if not count:continue
            feasible+=1;through+=count
            for p in list(range(a['middle_start']))+list(range(a['middle_end'],len(z))):consumption[p]+=count
        assert through==total and all(0<=c<=total for c in consumption)
        runs=protected_runs(z,consumption,j);all_runs.extend(runs)
        result_words.append(dict(word_index=j,units=z,consumption_counts=[str(c) for c in consumption],protected_positions=[i for i,c in enumerate(consumption) if c==0],runs=runs,arc_path_sum=str(through)))
    prefix_length=0
    while prefix_length<len(words[0]) and int(result_words[0]['consumption_counts'][prefix_length])==0:prefix_length+=1
    return dict(status='EXACT',reason=None,path_count=str(total),nodes=nodes,arcs=arc_count,globally_feasible_arcs=feasible,forward_levels=[{k:str(v) for k,v in level.items()} for level in forward],backward_levels=[{k:str(v) for k,v in level.items()} for level in backward],arc_levels=arcs,words=result_words,runs=all_runs,mandatory_first_prefix=words[0][:prefix_length])

def attribute(invariants,actual,negative,actual_matches):
    if invariants['status']!='EXACT':return dict(category='CENSORED',actual_core=None,negative_core=None,prefix=None)
    a=embed_runs(actual,invariants['runs']);n=embed_runs(negative,invariants['runs']) if negative is not None else None
    if actual_matches:
        if not a['compatible']:raise ValueError('Matched output violated necessary source invariant')
        category='MATCH_CORE_COMPATIBLE'
    elif a['vacuous']:category='FAIL_NO_PROTECTED_CORE'
    elif a['compatible']:category='FAIL_CORE_PRESERVED_BUT_RULES_FAIL'
    else:category='FAIL_MANDATORY_CORE_ABSENT'
    prefix=invariants['mandatory_first_prefix'];actual_ok=actual.startswith(prefix);negative_ok=negative.startswith(prefix) if negative is not None else None
    return dict(category=category,actual_core=a,negative_core=n,prefix=dict(units=prefix,length=len(prefix),actual_agrees=actual_ok,negative_agrees=negative_ok,negative_rejected=bool(prefix and negative is not None and not negative_ok),actual_agrees_but_negative_rejected=bool(prefix and actual_ok and negative is not None and not negative_ok)))
