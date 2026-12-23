"""Lazy exact existential queries for the finite unused-word inverse model.

No complete family enumeration, preference score, or uniqueness inference.
Every accepted partial map admits all remaining injective common-domain fills.
"""
import math,time


class _Budget(Exception):
    pass


def decide(plaintext_words, observed_occurrences, unit_inventory, atom_alphabet,
           queries=(), max_codeword_length=2, max_nodes=100000,
           max_states=100000,max_seconds=15):
    started=time.monotonic()
    if type(max_seconds) not in [int,float] or not math.isfinite(max_seconds) or not 0<max_seconds<=600:
        raise ValueError("Positive finite wall-clock budget <=600 seconds required")
    if (not isinstance(unit_inventory,(list,tuple)) or not unit_inventory
            or len(unit_inventory)>64 or len(set(unit_inventory))!=len(unit_inventory)
            or any(type(u) is not int or u<0 for u in unit_inventory)):
        raise ValueError('Distinct supplied nonnegative unit inventory required')
    if (not isinstance(atom_alphabet,(list,tuple)) or not atom_alphabet
            or len(set(atom_alphabet))!=len(atom_alphabet)
            or any(type(c) is not str or len(c)!=1 for c in atom_alphabet)):
        raise ValueError('Distinct literal one-codepoint atoms required')
    if (type(max_codeword_length) is not int or not 1<=max_codeword_length<=8
            or any(type(v) is not int or v<1 for v in [max_nodes,max_states])):
        raise ValueError('Positive bounded controls required')
    allowed=set(unit_inventory);alphabet=set(atom_alphabet)
    if (not isinstance(plaintext_words,(list,tuple))
            or any(not isinstance(w,(list,tuple)) or not w or len(w)>128
                   or any(type(u) is not int or u not in allowed for u in w)
                   for w in plaintext_words)):
        raise ValueError('Bounded literal unit words required')
    if (not isinstance(observed_occurrences,(list,tuple))
            or any(type(r) is not str or not r or len(r)>128
                   or any(c not in alphabet for c in r) for r in observed_occurrences)):
        raise ValueError('Bounded literal observed atom words required')
    words=sorted(set(map(tuple,plaintext_words)));raws=sorted(set(observed_occurrences))
    if (not isinstance(queries,(list,tuple)) or len(queries)>128
            or any(not isinstance(q,(list,tuple)) or len(q)!=2
                   or not isinstance(q[0],(list,tuple)) or tuple(q[0]) not in words
                   or q[1] not in raws for q in queries)):
        raise ValueError('Hypothetical readings must use existing words and raw types')
    domain=sum(len(alphabet)**n for n in range(1,max_codeword_length+1))
    if domain>4096:raise ValueError('Common codeword domain exceeds qualified bound')
    nodes=0;states=set();equation_calls=0;stop_reason=None;witness=None

    def result(status,certificate=None):
        return dict(status=status,witness=witness,nodes=nodes,distinct_states=len(states),
                    local_equation_calls=equation_calls,stop_reason=stop_reason,
                    negative_certificate=certificate,decision_not_key_enumeration=True,
                    no_key_or_reading_uniqueness_claim=True,unused_words_permitted=True,
                    codeword_domain_size=domain,no_native_or_semantic_claim=True,
                    time_limit_seconds=max_seconds,seconds=time.monotonic()-started)

    if domain<len(allowed):return result('IMPOSSIBLE','COMMON_DOMAIN_CAPACITY')
    if len(raws)>len(words):return result('IMPOSSIBLE','DISTINCT_RAW_TYPES_EXCEED_LEXICAL_TYPES')
    if any(not any(len(w)<=len(raw)<=len(w)*max_codeword_length for w in words) for raw in raws):
        return result('IMPOSSIBLE','NO_LEXICAL_WORD_WITH_FEASIBLE_NONEMPTY_LENGTH')

    def check_time():
        nonlocal stop_reason
        if time.monotonic()-started>=max_seconds:
            stop_reason="TIME_CAP";raise _Budget()

    def tick():
        check_time()
        nonlocal nodes,stop_reason
        if nodes>=max_nodes:stop_reason='NODE_CAP';raise _Budget()
        nodes+=1

    def extensions(word,raw,initial):
        """Stream exact local extensions, preserving all previous bindings."""
        nonlocal equation_calls
        equation_calls+=1;key=dict(initial);used=set(key.values())
        def visit(position,offset):
            tick()
            if position==len(word):
                if offset==len(raw):yield dict(key)
                return
            remaining=word[position:]
            low=sum(len(key[u]) if u in key else 1 for u in remaining)
            high=sum(len(key[u]) if u in key else max_codeword_length for u in remaining)
            if not low<=len(raw)-offset<=high:return
            unit=word[position]
            if unit in key:
                value=key[unit]
                if raw.startswith(value,offset):yield from visit(position+1,offset+len(value))
                return
            ceiling=min(max_codeword_length,len(raw)-offset-(len(word)-position-1))
            for length in range(1,ceiling+1):
                value=raw[offset:offset+length]
                if value in used:continue
                key[unit]=value;used.add(value)
                yield from visit(position+1,offset+length)
                used.remove(value);del key[unit]
        yield from visit(0,0)

    def children(phase,key,word_choices,raw):
        for word in word_choices:
            for extension in extensions(word,raw,key):yield phase,extension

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
                word,raw=queries[phase]
                stack.append(children(phase+1,key,[tuple(word)],raw));continue
            certain=[[i for i,w in enumerate(words) if set(w)<=set(key)
                      and ''.join(key[u] for u in w)==raw] for raw in raws]
            if all(certain):
                assert all(''.join(key[u] for u in word)==raw for word,raw in queries)
                witness=dict(bindings=[[u,key[u]] for u in sorted(key)],
                             unassigned_units=[u for u in unit_inventory if u not in key],
                             full_completion_count=math.perm(domain-len(key),len(allowed)-len(key)),
                             certain_lexical_witness_indices=certain,
                             witnesses_not_exhaustive_reading_domains=True)
                return result('POSSIBLE')
            index=min((i for i,choices in enumerate(certain) if not choices),key=lambda i:(len(raws[i]),i))
            raw=raws[index];choices=[]
            for word in words:
                check_time()
                if set(word)<=set(key):continue
                low=sum(len(key[u]) if u in key else 1 for u in word)
                high=sum(len(key[u]) if u in key else max_codeword_length for u in word)
                if low<=len(raw)<=high:choices.append(word)
            choices.sort(key=lambda word:(len(set(word)-set(key)),len(word),word))
            stack.append(children(phase,key,choices,raw))
    except _Budget:
        return result('UNKNOWN_CENSORED')
    finally:
        # Generator-local dictionaries are private; close iterators on early exit.
        for iterator in reversed(stack):
            close=getattr(iterator,'close',None)
            if close is not None:close()
    return result('IMPOSSIBLE','COMPLETE_LAZY_SEARCH')
