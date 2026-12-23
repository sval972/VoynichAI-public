"""Exact finite unit-word language, sharing equal residual dictionaries.

No language prior, normalization, message uniqueness or unknown-key inference.
"""
def compile_dictionary(words,max_trie_nodes=100000):
    if not isinstance(words,(list,tuple)) or len(words)>4096 or any(not isinstance(w,(list,tuple)) or not w or len(w)>128 or any(type(u) is not int or u<0 for u in w) for w in words):raise ValueError('Bounded nonempty literal unit words required')
    if type(max_trie_nodes) is not int or max_trie_nodes<1:raise ValueError('Positive trie-node cap required')
    unique=sorted(set(map(tuple,words)));alphabet=sorted({u for w in unique for u in w})
    if len(alphabet)>64:raise ValueError('Qualified unit alphabet <=64 required')
    trie=[dict(terminal=False,edges={})]
    for word in unique:
        node=0
        for unit in word:
            if unit not in trie[node]['edges']:
                if len(trie)>=max_trie_nodes:return dict(status='CENSORED',stop_reason='TRIE_NODE_CAP',root=None,nodes=None,trie_nodes=len(trie),input_words=len(words),distinct_unit_words=len(unique),duplicate_input_unit_words=len(words)-len(unique),unit_alphabet=alphabet)
                child=len(trie);trie[node]['edges'][unit]=child;trie.append(dict(terminal=False,edges={}))
            node=trie[node]['edges'][unit]
        trie[node]['terminal']=True
    states=[];intern={};mapped={}
    for index in range(len(trie)-1,-1,-1):
        original=trie[index];edges=tuple((unit,mapped[child]) for unit,child in sorted(original['edges'].items()));signature=(original['terminal'],edges)
        if signature not in intern:
            sid=len(states);intern[signature]=sid;minimum=[0] if original['terminal'] else [];maximum=[0] if original['terminal'] else []
            for unit,child in edges:
                if states[child]['min_remaining_units'] is not None:minimum.append(1+states[child]['min_remaining_units']);maximum.append(1+states[child]['max_remaining_units'])
            states.append(dict(state_id=sid,terminal=original['terminal'],edges=[list(e) for e in edges],min_remaining_units=min(minimum) if minimum else None,max_remaining_units=max(maximum) if maximum else None))
        mapped[index]=intern[signature]
    return dict(status='COMPLETE',stop_reason=None,root=mapped[0],nodes=states,trie_nodes=len(trie),input_words=len(words),distinct_unit_words=len(unique),duplicate_input_unit_words=len(words)-len(unique),unit_alphabet=alphabet,implicit_missing_transitions_reject=True,source_word_witnesses_not_replaced=True)

def match_bound_output(graph,raw,key,max_states=100000):
    """Membership using only fully bound words under a supplied literal key.

    A negative with an incomplete key says nothing about its future extensions.
    Returns one witness, never an exhaustive or unique reading domain.
    """
    if not isinstance(graph,dict) or graph.get('status')!='COMPLETE':raise ValueError('Complete dictionary graph required')
    if type(raw) is not str or len(raw)>128 or not isinstance(key,dict) or len(key)>64 or any(type(u) is not int or u<0 or type(v) is not str or not v or len(v)>128 for u,v in key.items()):raise ValueError('Literal bounded raw and partial key required')
    if type(max_states) is not int or max_states<1:raise ValueError('Positive state cap required')
    nodes=graph['nodes'];initial=(graph['root'],0);stack=[initial];previous={initial:None};processed=0;minimum=min(map(len,key.values())) if key else 0;maximum=max(map(len,key.values())) if key else 0
    def result(status,matched,witness=None):return dict(status=status,matched=matched,witness_word=witness,states=len(previous),processed_states=processed,bound_words_only=True,witnesses_not_exhaustive_or_unique=True)
    while stack:
        state=stack.pop();node,offset=state;record=nodes[node];processed+=1
        if offset==len(raw) and record['terminal']:
            word=[];cursor=state
            while previous[cursor] is not None:cursor,unit=previous[cursor];word.append(unit)
            word.reverse();return result('COMPLETE',True,word)
        if not key or record['min_remaining_units'] is None or not record['min_remaining_units']*minimum<=len(raw)-offset<=record['max_remaining_units']*maximum:continue
        for unit,child in record['edges']:
            if unit not in key or not raw.startswith(key[unit],offset):continue
            new=(child,offset+len(key[unit]))
            if new in previous:continue
            if len(previous)>=max_states:return result('CENSORED',None)
            previous[new]=(state,unit);stack.append(new)
    return result('COMPLETE',False)
