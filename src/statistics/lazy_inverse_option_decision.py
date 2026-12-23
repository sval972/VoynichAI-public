"""Exact positive existence with alternative raw routes for each observation.

Each observation needs ANY one option; all observations share one injective key.
No global UD, restricted-unit domains, probability or uniqueness inference.
"""
import math,time
class _Budget(Exception):pass

def decide_options(plaintext_words,observed_option_groups,unit_inventory,atom_alphabet,
                   queries=(),max_codeword_length=2,max_nodes=100000,max_states=100000,max_seconds=15):
    started=time.monotonic()
    if type(max_seconds) not in [int,float] or not math.isfinite(max_seconds) or not 0<max_seconds<=600:raise ValueError('Positive finite time budget <=600 required')
    if not isinstance(unit_inventory,(list,tuple)) or not unit_inventory or len(unit_inventory)>64 or len(set(unit_inventory))!=len(unit_inventory) or any(type(u) is not int or u<0 for u in unit_inventory):raise ValueError('Distinct nonnegative bounded units required')
    if not isinstance(atom_alphabet,(list,tuple)) or not atom_alphabet or len(atom_alphabet)>4096 or len(set(atom_alphabet))!=len(atom_alphabet) or any(type(c) is not str or len(c)!=1 or 0xd800<=ord(c)<=0xdfff for c in atom_alphabet):raise ValueError('Distinct scalar alphabet required')
    if type(max_codeword_length) is not int or not 1<=max_codeword_length<=8 or any(type(n) is not int or n<1 for n in [max_nodes,max_states]):raise ValueError('Positive bounded controls required')
    units=set(unit_inventory);alphabet=set(atom_alphabet)
    if not isinstance(plaintext_words,(list,tuple)) or len(plaintext_words)>4096 or any(not isinstance(w,(list,tuple)) or not w or len(w)>128 or any(type(u) is not int or u not in units for u in w) for w in plaintext_words):raise ValueError('Bounded literal dictionary required')
    if not isinstance(observed_option_groups,(list,tuple)) or len(observed_option_groups)>128 or any(not isinstance(g,(list,tuple)) or not g or len(g)>1024 or any(type(raw) is not str or not raw or len(raw)>128 or not set(raw)<=alphabet for raw in g) for g in observed_option_groups) or sum(map(len,observed_option_groups))>4096:raise ValueError('Nonempty bounded alternative groups required')
    words=sorted(set(map(tuple,plaintext_words)));groups=[sorted(set(g),key=lambda raw:(len(raw),raw)) for g in observed_option_groups];raw_union=set(raw for g in groups for raw in g)
    if not isinstance(queries,(list,tuple)) or len(queries)>128 or any(not isinstance(q,(list,tuple)) or len(q)!=2 or not isinstance(q[0],(list,tuple)) or tuple(q[0]) not in words or q[1] not in raw_union for q in queries):raise ValueError('Existing dictionary word/raw reading queries required')
    domain=sum(len(alphabet)**n for n in range(1,max_codeword_length+1))
    if domain>4096:raise ValueError('Qualified common codeword domain <=4096 required')
    nodes=0;states=set();equation_calls=0;stop_reason=None;witness=None
    def result(status,certificate=None):return dict(status=status,witness=witness,nodes=nodes,distinct_states=len(states),local_equation_calls=equation_calls,stop_reason=stop_reason,negative_certificate=certificate,codeword_domain_size=domain,time_limit_seconds=max_seconds,seconds=time.monotonic()-started,alternatives_are_disjunctions=True,all_observations_share_one_key=True,unused_words_permitted=True,no_key_reading_probability_or_global_UD_claim=True)
    if domain<len(units):return result('IMPOSSIBLE','COMMON_DOMAIN_CAPACITY')
    if len({g[0] for g in groups if len(g)==1})>len(words):return result('IMPOSSIBLE','DISTINCT_SINGLETON_RAWS_EXCEED_DICTIONARY')
    lengths={len(w) for w in words}
    if any(not any(any(n<=len(raw)<=n*max_codeword_length for n in lengths) for raw in g) for g in groups):return result('IMPOSSIBLE','NO_OPTION_HAS_FEASIBLE_LEXICAL_LENGTH')
    def check_time():
        nonlocal stop_reason
        if time.monotonic()-started>=max_seconds:stop_reason='TIME_CAP';raise _Budget()
    def tick():
        nonlocal nodes,stop_reason
        check_time()
        if nodes>=max_nodes:stop_reason='NODE_CAP';raise _Budget()
        nodes+=1
    def extensions(word,raw,initial):
        nonlocal equation_calls
        equation_calls+=1;key=dict(initial);used=set(key.values())
        def visit(position,offset):
            tick()
            if position==len(word):
                if offset==len(raw):yield dict(key)
                return
            remaining=word[position:];low=sum(len(key[u]) if u in key else 1 for u in remaining);high=sum(len(key[u]) if u in key else max_codeword_length for u in remaining)
            if not low<=len(raw)-offset<=high:return
            u=word[position]
            if u in key:
                value=key[u]
                if raw.startswith(value,offset):yield from visit(position+1,offset+len(value))
                return
            ceiling=min(max_codeword_length,len(raw)-offset-(len(word)-position-1))
            for n in range(1,ceiling+1):
                value=raw[offset:offset+n]
                if value in used:continue
                key[u]=value;used.add(value);yield from visit(position+1,offset+n);used.remove(value);del key[u]
        yield from visit(0,0)
    def children(phase,key,choices):
        for raw,word in choices:
            for extension in extensions(word,raw,key):yield phase,extension
    def certain_choices(key):
        encoded=[]
        for i,word in enumerate(words):
            check_time()
            if set(word)<=set(key):encoded.append((i,''.join(key[u] for u in word)))
        certain=[]
        for group in groups:
            choices=[]
            for option,raw in enumerate(group):
                check_time();choices.extend([[option,i] for i,value in encoded if value==raw])
            certain.append(choices)
        return certain
    stack=[iter([(0,{})])]
    try:
        while stack:
            check_time()
            try:phase,key=next(stack[-1])
            except StopIteration:stack.pop();continue
            tick();signature=(phase,tuple(sorted(key.items())))
            if signature in states:continue
            if len(states)>=max_states:stop_reason='STATE_CAP';raise _Budget()
            states.add(signature)
            if phase<len(queries):
                word,raw=queries[phase];stack.append(children(phase+1,key,[(raw,tuple(word))]));continue
            certain=certain_choices(key)
            if all(certain):
                assert all(''.join(key[u] for u in word)==raw for word,raw in queries)
                witness=dict(bindings=[[u,key[u]] for u in sorted(key)],unassigned_units=[u for u in unit_inventory if u not in key],full_completion_count=math.perm(domain-len(key),len(units)-len(key)),certain_option_lexical_witness_indices=certain,witnesses_not_exhaustive_reading_domains=True);return result('POSSIBLE')
            index=min((i for i,c in enumerate(certain) if not c),key=lambda i:(min(map(len,groups[i])),i));choices=[]
            for raw in groups[index]:
                for word in words:
                    check_time()
                    if set(word)<=set(key):continue
                    low=sum(len(key[u]) if u in key else 1 for u in word);high=sum(len(key[u]) if u in key else max_codeword_length for u in word)
                    if low<=len(raw)<=high:choices.append((raw,word))
            choices.sort(key=lambda p:(len(set(p[1])-set(key)),len(p[1]),p[1],len(p[0]),p[0]));stack.append(children(phase,key,choices))
    except _Budget:return result('UNKNOWN_CENSORED')
    finally:
        for iterator in reversed(stack):
            close=getattr(iterator,'close',None)
            if close is not None:close()
    return result('IMPOSSIBLE','COMPLETE_LAZY_OPTION_SEARCH')
