"""Additive exact counting adapter; frozen E692 search body otherwise identical."""
from collections import defaultdict
from src.statistics.joint_stream_key import WordLanguage,validate,aligned_membership

def segmentation_counts_by_lengths(text,words):
    allowed=set(words)
    if len(allowed)!=len(words) or any(not isinstance(w,str) or not w for w in words):raise ValueError('Unique nonempty dictionary strings required')
    if not text:return dict(count=0,boundary_witnesses=[])
    lengths=sorted({len(w) for w in words});n=len(text);counts=[0]*(n+1);counts[0]=1;witnesses=[[] for _ in range(n+1)];witnesses[0]=[[]]
    for end in range(1,n+1):
        matching=[]
        for length in lengths:
            if length>end:break
            word=text[end-length:end]
            if word in allowed:matching.append((word,end-length))
        for word,begin in sorted(matching):
            counts[end]+=counts[begin]
            for prefix in witnesses[begin]:
                cuts=prefix+[end]
                if len(witnesses[end])<2 and cuts not in witnesses[end]:witnesses[end].append(cuts)
    return dict(count=counts[n],boundary_witnesses=witnesses[n])

def infer_stream_keys_fast_counts(units,domains,words,eligible,literal_values_distinct=False,max_nodes=1000000,gap_positions=None):
    if type(literal_values_distinct) is not bool:raise ValueError('Explicit boolean literal-distinctness setting required')
    gaps=[] if gap_positions is None else list(gap_positions);actions=validate(units,domains,words,eligible,gaps,max_nodes);eligible=set(eligible);alphabet=sorted(actions);column={u:i for i,u in enumerate(alphabet)};language=WordLanguage(words);stack=[(0,tuple([-1]*len(alphabet)),None,frozenset([0]),'',[])];found=[];nodes=pruned=copy_failures=collision_prunes=0
    while stack and nodes<max_nodes:
        pos,assigned,memory,lex,text,path=stack.pop();nodes+=1
        if pos==len(units):
            if text and 0 in lex:
                assert all(x>=0 for x in assigned);key=dict(zip(alphabet,assigned,strict=True));seg=segmentation_counts_by_lengths(text,words);assert seg['count']>0;aligned,groups=aligned_membership(units,key,actions,words,gaps,eligible);found.append(dict(assignment_indices=list(assigned),observed_key={u:dict(domains[u][key[u]]) for u in alphabet},projected_text=text,segmentation=seg,action_certificate=path,aligned_gap_comparator=aligned,aligned_group_words=groups))
            continue
        u=units[pos];ci=column[u];options=range(len(actions[u])) if assigned[ci]<0 else [assigned[ci]];children=[]
        for ai in options:
            kind,output=actions[u][ai]
            if literal_values_distinct and assigned[ci]<0 and kind=='LITERAL' and any(j!=ci and x>=0 and actions[alphabet[j]][x]==('LITERAL',output) for j,x in enumerate(assigned)):
                collision_prunes+=1;continue
            next_memory=memory
            if kind=='COPY':
                if memory is None or memory not in eligible:copy_failures+=1;continue
                output=memory
            elif kind=='NULL':output=''
            if output:next_memory=output[-1]
            nextlex=language.emit(lex,output)
            if not nextlex:pruned+=1;continue
            new=list(assigned);new[ci]=ai;step=dict(input_index=pos,unit=u,domain_action_index=ai,emitted_text=output,memory_before=memory,memory_after=next_memory);children.append((pos+1,tuple(new),next_memory,nextlex,text+output,path+[step]))
        stack.extend(reversed(children))
    censored=bool(stack);classes=defaultdict(list)
    for i,r in enumerate(found):classes[r['projected_text']].append(i)
    key_status='UNRESOLVED_CENSORED' if censored else ('NO_COMPATIBLE_OBSERVED_MAP' if not found else 'UNIQUE_OBSERVED_MAP' if len(found)==1 else 'MULTIPLE_OBSERVED_MAPS')
    reading_status='UNRESOLVED_CENSORED' if censored else ('NO_READING' if not classes else 'UNIQUE_PROJECTED_STRING' if len(classes)==1 else 'MULTIPLE_PROJECTED_STRINGS')
    return dict(status='CENSORED_NODE_LIMIT' if censored else 'COMPLETE',key_status=key_status,reading_status=reading_status,observed_alphabet=alphabet,compatible_keys=found,distinct_readings=[dict(projected_text=t,key_indices=ids,segmentation_count=found[ids[0]]['segmentation']['count']) for t,ids in sorted(classes.items())],compatible_observed_maps=len(found),distinct_projected_strings=len(classes),aligned_compatible_maps=sum(r['aligned_gap_comparator'] for r in found),nodes_visited=nodes,prefix_prunes=pruned,undefined_copy_prunes=copy_failures,literal_collision_prunes=collision_prunes,node_cap=max_nodes,unexplored_frontier_count=len(stack),unexplored_frontier=[dict(next_input_position=p,assignment_indices=list(a),memory=m,lexical_state_ids=sorted(l),decoded_prefix=t) for p,a,m,l,t,path in stack],cipher_gaps_used_only_for_separate_comparator=True,no_unobserved_unit_padding=True,no_teacher_key_or_target_received=True)
