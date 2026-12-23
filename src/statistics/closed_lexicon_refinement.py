"""Necessary incidence partitions and bounded exact keys for equal closed word sets.

Each character is an opaque supplied unit. This does not segment Unicode,
interpret word multiplicities, or apply to an open dictionary superset.
"""
from collections import Counter
from itertools import permutations,product
from math import factorial


def _words(values):
    values=list(values)
    if any(not isinstance(w,str) or not w for w in values):
        raise ValueError('Nonempty literal unit sequences required')
    return sorted(set(values))


def _palette(left,right):
    palette={s:i for i,s in enumerate(sorted(set(left+right)))}
    return [palette[s] for s in left],[palette[s] for s in right]


def refine(queries,dictionary):
    """Refuse unequal word counts; otherwise refine necessary isomorphism colors.

    Equality is of distinct word types, not occurrence counts. A fixed bijection
    of the complete observed unit inventories induces an injection of words;
    equal finite word counts then force equality of the transformed word sets.
    """
    q,d=_words(queries),_words(dictionary)
    if len(q)!=len(d):
        return dict(status='REFUSED_UNEQUAL_WORD_TYPE_COUNTS',query_types=len(q),dictionary_types=len(d))
    qu,du=sorted(set(''.join(q))),sorted(set(''.join(d)))
    if len(qu)!=len(du):return dict(status='EXACT_NO_BIJECTION_UNIT_COUNTS',query_units=len(qu),dictionary_units=len(du))
    wc=[[len(w) for w in words] for words in (q,d)]
    wc[0],wc[1]=_palette(wc[0],wc[1])
    uc=[[0]*len(units) for units in (qu,du)]
    trace=[]
    for round_index in range(1,2*(len(q)+len(qu))+2):
        before=(len(set(wc[0]+wc[1])),len(set(uc[0]+uc[1])))
        ws=[]
        for words,units,colors,old in zip((q,d),(qu,du),uc,wc):
            lookup=dict(zip(units,colors))
            ws.append([(old[i],tuple(lookup[u] for u in word)) for i,word in enumerate(words)])
        wc=list(_palette(ws[0],ws[1]))
        us=[]
        for words,units,old,colors in zip((q,d),(qu,du),uc,wc):
            occurrences={u:[] for u in units}
            for word,color in zip(words,colors):
                for position,u in enumerate(word):occurrences[u].append((color,position))
            us.append([(old[i],tuple(sorted(occurrences[u]))) for i,u in enumerate(units)])
        uc=list(_palette(us[0],us[1]))
        after=(len(set(wc[0]+wc[1])),len(set(uc[0]+uc[1])))
        trace.append(dict(round=round_index,word_colors=after[0],unit_colors=after[1]))
        if Counter(wc[0])!=Counter(wc[1]) or Counter(uc[0])!=Counter(uc[1]):
            return dict(status='EXACT_NO_BIJECTION_COLOR_COUNTS',rounds=trace)
        if after==before:break
    else:raise AssertionError('Monotone finite refinement failed to stabilize')
    classes=[]
    for color in sorted(set(uc[0])):
        a=[u for u,c in zip(qu,uc[0]) if c==color]
        b=[u for u,c in zip(du,uc[1]) if c==color]
        assert len(a)==len(b)
        classes.append(dict(query_units=a,dictionary_units=b))
    return dict(status='NECESSARY_STABLE_PARTITION',rounds=trace,classes=classes,
        query_types=len(q),dictionary_types=len(d),units=len(qu),
        forced_singleton_pairs=[[r['query_units'][0],r['dictionary_units'][0]] for r in classes if len(r['query_units'])==1],
        partition_bijection_bound=__import__('math').prod(factorial(len(r['query_units'])) for r in classes),
        not_sufficient_until_exact_word_set_check=True)


def solve_closed(queries,dictionary,permutation_cap=10000):
    if not isinstance(permutation_cap,int) or isinstance(permutation_cap,bool) or permutation_cap<1:
        raise ValueError('Positive integer permutation cap required')
    q,d=_words(queries),_words(dictionary)
    result=refine(q,d)
    if result['status'].startswith('REFUSED'):return result
    if result['status'].startswith('EXACT_NO'):return dict(**result,keys=[],complete=True)
    if result['partition_bijection_bound']>permutation_cap:
        return dict(**result,search_status='CENSORED_PARTITION_PERMUTATIONS',keys=None,complete=False)
    classes=result['classes'];target=set(d);keys=[];attempts=0
    for choices in product(*(permutations(r['dictionary_units']) for r in classes)):
        mapping={u:v for r,choice in zip(classes,choices) for u,v in zip(r['query_units'],choice)}
        attempts+=1
        if {''.join(mapping[u] for u in w) for w in q}==target:keys.append([list(pair) for pair in sorted(mapping.items())])
    assert attempts==result['partition_bijection_bound']
    return dict(**result,search_status='COMPLETE_EXACT_WORD_SET_CHECK',keys=sorted(keys),complete=True,permutations_checked=attempts)
