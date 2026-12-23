"""Independent prefix-word-position search and forward segmentation DAG counts.

No producer trie/search/count imports. Public function receives requests only.
"""
def segmentation_count(text,wordset,lengths):
    if not text:return 0
    counts=[0]*(len(text)+1);counts[0]=1
    for start in range(len(text)):
        if not counts[start]:continue
        for length in lengths:
            end=start+length
            if end>len(text):break
            if text[start:end] in wordset:counts[end]+=counts[start]
    return counts[-1]

def search(request,max_nodes):
    units=request['units'];domains=request['domains'];words=request['words'];wordset=set(words);lengths=sorted({len(w) for w in words});eligible=set(request['eligible']);columns=sorted(domains);index={u:i for i,u in enumerate(columns)};prefixes={''}
    for w in words:
        for end in range(1,len(w)+1):prefixes.add(w[:end])
    prefixid={p:i for i,p in enumerate(sorted(prefixes))};stack=[dict(position=0,assignment=tuple([-1]*len(columns)),memory=None,text='',word_starts=frozenset([0]),path=[])];found=[];nodes=badprefix=badcopy=badcollision=0;count_cache={}
    def extended(text,starts,emission):
        for c in emission:
            text+=c;following={j for j in starts if text[j:] in prefixes}
            if not following:return None
            if any(text[j:] in wordset for j in following):following.add(len(text))
            starts=frozenset(following)
        return text,starts
    while stack and nodes<max_nodes:
        s=stack.pop();nodes+=1;pos=s['position'];assignment=s['assignment'];memory=s['memory'];text=s['text'];starts=s['word_starts']
        if pos==len(units):
            if text and len(text) in starts:
                if text not in count_cache:count_cache[text]=segmentation_count(text,wordset,lengths)
                assert count_cache[text]>0;mapping={u:dict(domains[u][assignment[j]]) for j,u in enumerate(columns)};chunks=[];groups=[];gapset=set(request['gap_positions'])|{len(units)}
                for step in s['path']:
                    chunks.append(step['emitted_text'])
                    if step['input_index']+1 in gapset:groups.append(''.join(chunks));chunks=[]
                aligned=all(g in wordset for g in groups);found.append(dict(assignment_indices=list(assignment),observed_key=mapping,projected_text=text,segmentation_count=count_cache[text],action_certificate=s['path'],aligned_gap_comparator=aligned,aligned_group_words=groups if aligned else []))
            continue
        unit=units[pos];ci=index[unit];choices=range(len(domains[unit])) if assignment[ci]<0 else [assignment[ci]];children=[]
        for choice in choices:
            action=domains[unit][choice];kind=action['kind'];emission=action.get('text','')
            if request['literal_values_distinct'] and assignment[ci]<0 and kind=='LITERAL':
                occupied=[domains[u][assignment[j]].get('text') for j,u in enumerate(columns) if j!=ci and assignment[j]>=0 and domains[u][assignment[j]]['kind']=='LITERAL']
                if emission in occupied:badcollision+=1;continue
            after=memory
            if kind=='COPY':
                if memory is None or memory not in eligible:badcopy+=1;continue
                emission=memory
            if emission:after=emission[-1]
            ext=extended(text,starts,emission)
            if ext is None:badprefix+=1;continue
            updated=list(assignment);updated[ci]=choice;newtext,newstarts=ext;step=dict(input_index=pos,unit=unit,domain_action_index=choice,emitted_text=emission,memory_before=memory,memory_after=after);children.append(dict(position=pos+1,assignment=tuple(updated),memory=after,text=newtext,word_starts=newstarts,path=s['path']+[step]))
        stack.extend(reversed(children))
    frontier=[dict(next_input_position=s['position'],assignment_indices=list(s['assignment']),memory=s['memory'],lexical_state_ids=sorted(prefixid[s['text'][j:]] for j in s['word_starts']),decoded_prefix=s['text']) for s in stack]
    return dict(status='CENSORED_NODE_LIMIT' if stack else 'COMPLETE',compatible_keys=found,nodes_visited=nodes,prefix_prunes=badprefix,undefined_copy_prunes=badcopy,literal_collision_prunes=badcollision,unexplored_frontier=frontier,unexplored_frontier_count=len(stack))

def check_against_result(request,result):
    independent=search(request,result['node_cap']);assert independent['status']==result['status']
    for field in ['nodes_visited','prefix_prunes','undefined_copy_prunes','literal_collision_prunes','unexplored_frontier_count','unexplored_frontier']:assert independent[field]==result[field],field
    assert len(independent['compatible_keys'])==len(result['compatible_keys']);allowed=set(request['words'])
    for x,y in zip(independent['compatible_keys'],result['compatible_keys'],strict=True):
        for field in ['assignment_indices','observed_key','projected_text','action_certificate','aligned_gap_comparator','aligned_group_words']:assert x[field]==y[field],field
        assert x['segmentation_count']==y['segmentation']['count']
        for cuts in y['segmentation']['boundary_witnesses']:
            assert cuts and cuts[-1]==len(y['projected_text']) and cuts==sorted(set(cuts));start=0
            for end in cuts:assert y['projected_text'][start:end] in allowed;start=end
    return independent
