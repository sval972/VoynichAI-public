"""Exact finite-domain common-key inference with a word-concatenation automaton.

This module performs no file/network reads and receives no teacher key or target.
Lexical boundaries are epsilon annotations; decoder letter memory is preserved.
"""
from collections import defaultdict

def action_tuple(action):
    if not isinstance(action,dict) or action.get('kind') not in ('LITERAL','NULL','COPY'):raise ValueError('Invalid action')
    if action['kind']=='LITERAL':
        if set(action)!=set(['kind','text']) or not isinstance(action['text'],str) or not action['text']:raise ValueError('Nonempty literal required')
        return ('LITERAL',action['text'])
    if set(action)!=set(['kind']):raise ValueError('Nonliteral action has extra fields')
    return (action['kind'],'')

def validate(units,domains,words,eligible,gaps,max_nodes):
    if not isinstance(units,(list,tuple)) or not units or any(not isinstance(u,str) or not u for u in units):raise ValueError('Explicit nonempty unit sequence required')
    if not isinstance(domains,dict):raise ValueError('Explicit observed-unit domain mapping required')
    if set(domains)!=set(units):raise ValueError('Domains must match observed units exactly')
    if not isinstance(words,(list,tuple,set,frozenset)):raise ValueError('Explicit dictionary collection required')
    if any(not isinstance(w,str) or not w for w in words) or len(set(words))!=len(words):raise ValueError('Unique nonempty dictionary strings required')
    if any(not isinstance(c,str) or len(c)!=1 for c in eligible):raise ValueError('Eligibility requires single characters')
    if type(max_nodes) is not int or max_nodes<1:raise ValueError('Positive node cap required')
    if list(gaps)!=sorted(set(gaps)) or any(type(g) is not int or not 0<g<len(units) for g in gaps):raise ValueError('Canonical interior gap positions required')
    result={}
    for u,values in domains.items():
        if not isinstance(values,(list,tuple)) or not values:raise ValueError('Nonempty action domain required')
        actions=[action_tuple(v) for v in values]
        if len(set(actions))!=len(actions):raise ValueError('Duplicate domain actions')
        result[u]=actions
    return result

class WordLanguage:
    def __init__(self,words):
        self.next=[{}];self.terminal=set();self.cache={}
        for word in sorted(words):
            state=0
            for c in word:
                if c not in self.next[state]:self.next[state][c]=len(self.next);self.next.append({})
                state=self.next[state][c]
            self.terminal.add(state)
    def emit(self,states,text):
        key=(states,text)
        if key in self.cache:return self.cache[key]
        for c in text:
            states=frozenset(self.next[s][c] for s in states if c in self.next[s])
            if not states:break
            if self.terminal.intersection(states):states=states|frozenset([0])
        self.cache[key]=states;return states

def segmentations(text,words):
    if not text:return dict(count=0,boundary_witnesses=[])
    n=len(text);counts=[0]*(n+1);counts[0]=1;witnesses=[[] for _ in range(n+1)];witnesses[0]=[[]]
    for end in range(1,n+1):
        for word in sorted(words):
            begin=end-len(word)
            if begin<0 or text[begin:end]!=word:continue
            counts[end]+=counts[begin]
            for prefix in witnesses[begin]:
                cuts=prefix+[end]
                if len(witnesses[end])<2 and cuts not in witnesses[end]:witnesses[end].append(cuts)
    return dict(count=counts[n],boundary_witnesses=witnesses[n])

def aligned_membership(units,assignment,domains,words,gaps,eligible):
    memory=None;pieces=[];groups=[];ends=set(gaps)|{len(units)};allowed=set(words)
    for i,u in enumerate(units):
        kind,text=domains[u][assignment[u]]
        if kind=='COPY':
            if memory is None or memory not in eligible:return False,[]
            text=memory
        elif kind=='NULL':text=''
        if text:memory=text[-1]
        pieces.append(text)
        if i+1 in ends:
            word=''.join(pieces)
            if word not in allowed:return False,[]
            groups.append(word);pieces=[]
    return True,groups

def infer_stream_keys(units,domains,words,eligible,literal_values_distinct=False,max_nodes=1000000,gap_positions=None):
    if type(literal_values_distinct) is not bool:raise ValueError('Explicit boolean literal-distinctness setting required')
    gaps=[] if gap_positions is None else list(gap_positions);actions=validate(units,domains,words,eligible,gaps,max_nodes);eligible=set(eligible);alphabet=sorted(actions);column={u:i for i,u in enumerate(alphabet)};language=WordLanguage(words);stack=[(0,tuple([-1]*len(alphabet)),None,frozenset([0]),'',[])];found=[];nodes=pruned=copy_failures=collision_prunes=0
    while stack and nodes<max_nodes:
        pos,assigned,memory,lex,text,path=stack.pop();nodes+=1
        if pos==len(units):
            if text and 0 in lex:
                assert all(x>=0 for x in assigned);key=dict(zip(alphabet,assigned,strict=True));seg=segmentations(text,words);assert seg['count']>0;aligned,groups=aligned_membership(units,key,actions,words,gaps,eligible);found.append(dict(assignment_indices=list(assigned),observed_key={u:dict(domains[u][key[u]]) for u in alphabet},projected_text=text,segmentation=seg,action_certificate=path,aligned_gap_comparator=aligned,aligned_group_words=groups))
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
