"""Exact finite-presentation relabeling symmetries, not general key identifiability."""
from collections import Counter,defaultdict
from itertools import permutations
from math import factorial
import time

def analyze_presentation(alphabet,words,triples,max_tested=1000000,max_certificates=10000,seconds_cap=60,on_certificate=None,on_checkpoint=None):
    start=time.perf_counter();alphabet=tuple(alphabet);words=tuple(words);triples=tuple(tuple(t) for t in triples)
    if not alphabet or len(set(alphabet))!=len(alphabet) or any(not isinstance(a,str) or len(a)!=1 for a in alphabet):raise ValueError('Unique single-unit alphabet')
    aset=set(alphabet)
    if not words or len(set(words))!=len(words) or any(not isinstance(w,str) or not w or set(w)-aset for w in words):raise ValueError('Unique nonempty known-unit words')
    if any(len(t)!=3 or any(not isinstance(s,str) or set(s)-aset for s in t) or not t[0] or not t[2] for t in triples):raise ValueError('Positive known-unit joining triples')
    if any(type(n) is not int or n<0 for n in (max_tested,max_certificates)) or seconds_cap<0:raise ValueError('Nonnegative caps')
    words=tuple(sorted(words));wordset=set(words);rulecounter=Counter(triples);ids={u:i for i,u in enumerate(alphabet)};profiles=[Counter() for a in alphabet]
    for w in words:
        for j,u in enumerate(w):profiles[ids[u]]['WORD',len(w),j]+=1
    for triple in triples:
        for field,s in zip(('RULE_U','RULE_V','RULE_W'),triple):
            for j,u in enumerate(s):profiles[ids[u]][field,len(s),j]+=1
    groups=defaultdict(list)
    for i,profile in enumerate(profiles):groups[tuple(sorted(profile.items()))].append(i)
    classes=sorted(groups.values(),key=lambda g:g[0]);inactive=[i for i,p in enumerate(profiles) if not p];active=[i for i,p in enumerate(profiles) if p];activeclasses=[g for g in classes if profiles[g[0]]]
    candidate_bound=1
    for g in activeclasses:candidate_bound*=factorial(len(g))
    inactivefactor=factorial(len(inactive));mapping=list(range(len(alphabet)))
    def candidates(j=0):
        if j==len(activeclasses):yield tuple(mapping);return
        group=activeclasses[j]
        for image in permutations(group):
            for source,target in zip(group,image):mapping[source]=target
            yield from candidates(j+1)
    accepted=[];tested=0;reason=None;decision=None
    for candidate_index,mapping_tuple in enumerate(candidates()):
        if time.perf_counter()-start>=seconds_cap:reason='TIME_CAP'
        elif tested>=max_tested:reason='TESTED_CAP'
        elif len(accepted)>=max_certificates:reason='CERTIFICATE_CAP'
        if reason:
            decision=dict(next_candidate_index=candidate_index,next_mapping=list(mapping_tuple),tested=tested,certificates=len(accepted));break
        table={ord(u):alphabet[mapping_tuple[i]] for i,u in enumerate(alphabet)};tested+=1
        wordok=all(w.translate(table) in wordset for w in words)
        if wordok and Counter(tuple(s.translate(table) for s in t) for t in triples)==rulecounter:
            accepted.append(mapping_tuple)
            if on_certificate is not None:on_certificate(tested-1,mapping_tuple)
        if on_checkpoint is not None and tested%1000==0:on_checkpoint(tested,len(accepted))
    complete=reason is None;assert not complete or tested==candidate_bound
    images={i:set() for i in range(len(alphabet))}
    for perm in accepted:
        for i,j in enumerate(perm):images[i].add(j)
    # All inactive permutations are established analytically, not enumerated.
    for i in inactive:images[i].update(inactive)
    orbits=None
    if complete:
        assert accepted and all(i in images[i] for i in images)
        orbits=sorted({tuple(sorted(v)) for v in images.values()},key=lambda g:g[0]);assert sum(map(len,orbits))==len(alphabet)
    nontrivial=any(any(p[i]!=i for i in active) for p in accepted)
    summary=dict(status='EXACT' if complete else 'CENSORED',reason=reason,alphabet_units=len(alphabet),active_units=len(active),inactive_units=len(inactive),profile_classes=len(classes),active_profile_classes=len(activeclasses),active_candidate_bound=str(candidate_bound),tested_active_candidates=tested,stored_active_certificates=len(accepted),active_group_order_exact=str(len(accepted)) if complete else None,inactive_factorial=str(inactivefactor),full_presentation_group_order_exact=str(len(accepted)*inactivefactor) if complete else None,full_group_order_lower_bound=str(len(accepted)*inactivefactor),P1='PASS_NONTRIVIAL_ACTIVE_PRESENT' if nontrivial else 'FAIL_IDENTITY_ONLY_ACTIVE' if complete else 'UNRESOLVED',seconds=time.perf_counter()-start,presentation_preserving_only=True,accepted_language_or_finite_key_identifiability_claim=False)
    return dict(summary=summary,profiles=[dict(unit_id=i,unit=u,profile=[[kind,length,pos,count] for (kind,length,pos),count in sorted(profiles[i].items())]) for i,u in enumerate(alphabet)],classes=[dict(members=g,active=bool(profiles[g[0]])) for g in classes],inactive=inactive,active_maps=[list(p) for p in accepted],certified_images={str(i):sorted(v) for i,v in images.items()},exact_orbits=[list(g) for g in orbits] if orbits is not None else None,censor_decision=decision)
