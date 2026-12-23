"""Exact explicit-witness cylinders of injective finite inverse-code assignments.

Witness words prove key feasibility; they are not exhaustive reading domains.
"""
import math
from src.statistics.unit_expansion_crib import solve_cribs

def infer_families(plaintext_words,observed_occurrences,unit_inventory,atom_alphabet,max_codeword_length=2,max_states=10000,max_families=256,max_local_calls=100000,max_local_nodes=10000,max_local_solutions=256):
    if not isinstance(unit_inventory,(list,tuple)) or not unit_inventory or len(unit_inventory)>64 or len(set(unit_inventory))!=len(unit_inventory) or any(type(u) is not int or u<0 for u in unit_inventory):raise ValueError('Distinct supplied nonnegative unit inventory required')
    if not isinstance(atom_alphabet,(list,tuple)) or not atom_alphabet or len(set(atom_alphabet))!=len(atom_alphabet) or any(type(c) is not str or len(c)!=1 for c in atom_alphabet):raise ValueError('Distinct literal one-codepoint atom alphabet required')
    if type(max_codeword_length) is not int or not 1<=max_codeword_length<=8 or any(type(v) is not int or v<1 for v in [max_states,max_families,max_local_calls,max_local_nodes,max_local_solutions]):raise ValueError('Positive bounded controls required')
    units=list(unit_inventory);alphabet=sorted(atom_alphabet);allowed=set(units)
    if not isinstance(plaintext_words,(list,tuple)) or any(not isinstance(w,(list,tuple)) or not w or len(w)>128 or any(type(u) is not int or u not in allowed for u in w) for w in plaintext_words):raise ValueError('Bounded literal unit words required')
    if not isinstance(observed_occurrences,(list,tuple)) or any(type(w) is not str or not w or len(w)>128 or any(c not in alphabet for c in w) for w in observed_occurrences):raise ValueError('Bounded literal observed atom words required')
    domain=sum(len(alphabet)**n for n in range(1,max_codeword_length+1))
    if domain>4096:raise ValueError('Symbolic domain exceeds qualified bound')
    vocabulary=sorted(set(tuple(w) for w in plaintext_words));rawtypes=sorted(set(observed_occurrences));total_space=math.perm(domain,len(units)) if domain>=len(units) else 0;stack=[{}] if total_space else [];discovered={()} if total_space else set();families=[];visited=0;calls=0;local_nodes=0;dominated=0;cause=None;censored_local_call=None
    def contained(a,b):return all(u in b and b[u]==value for u,value in a.items())
    def witnesses(key):return [[i for i,w in enumerate(vocabulary) if all(u in key for u in w) and ''.join(key[u] for u in w)==raw] for raw in rawtypes]
    while stack and cause is None:
        key=stack.pop();visited+=1
        if any(contained(f,key) for f in families):dominated+=1;continue
        certain=witnesses(key)
        if all(certain):
            families=[f for f in families if not contained(key,f)];families.append(key)
            if len(families)>=max_families:cause='FAMILY_CAP'
            continue
        index=min((i for i,w in enumerate(certain) if not w),key=lambda i:(len(rawtypes[i]),i));raw=rawtypes[index];keyset=set(key);candidates=[]
        for word in vocabulary:
            if set(word)<=keyset:continue
            lo=sum(len(key[u]) if u in key else 1 for u in word);hi=sum(len(key[u]) if u in key else max_codeword_length for u in word)
            if lo<=len(raw)<=hi:candidates.append(word)
        candidates.sort(key=lambda word:(len(set(word)-keyset),len(word),word))
        children=[]
        for word in candidates:
            if calls>=max_local_calls:cause='LOCAL_CALL_CAP';break
            calls+=1;seeds=sorted(key);equations=[[u] for u in seeds]+[list(word)];texts=[key[u] for u in seeds]+[raw];result=solve_cribs(equations,texts,max_expansion=max_codeword_length,max_nodes=max_local_nodes,max_solutions=max_local_solutions);local_nodes+=result['nodes']
            if result['status']!='COMPLETE':cause='LOCAL_EQUATION_CENSORED';censored_local_call=dict(prior_bindings=[[u,key[u]] for u in sorted(key)],candidate_word=list(word),raw_word=raw,local_result=result);break
            for solution in result['solutions']:
                extension=dict(solution);assert contained(key,extension);signature=tuple(sorted(extension.items()))
                if signature in discovered:continue
                if len(discovered)>=max_states:cause='STATE_CAP';break
                discovered.add(signature);children.append(extension)
            if cause is not None:break
        stack.extend(reversed(children))
    records=[]
    for key in sorted(families,key=lambda f:tuple(sorted(f.items()))):
        s=len(key);completions=math.perm(domain-s,len(units)-s);records.append(dict(bindings=[[u,key[u]] for u in sorted(key)],unassigned_units=[u for u in units if u not in key],full_injective_completion_count=completions,certain_lexical_witness_indices=witnesses(key),witnesses_not_exhaustive_reading_domains=True))
    lower=max((r['full_injective_completion_count'] for r in records),default=0);upper=min(total_space,sum(r['full_injective_completion_count'] for r in records)) if cause is None else total_space
    return dict(status='CENSORED' if cause is not None else 'COMPLETE',stop_reason=cause,censored_local_call=censored_local_call,pending_search_states=len(stack),families=records,family_count=len(records),visited_states=visited,discovered_states=len(discovered),local_calls=calls,local_equation_nodes=local_nodes,dominated_states=dominated,codeword_domain_size=domain,total_prior_full_key_space=total_space,compatible_full_key_count_lower_bound=lower,compatible_full_key_count_upper_bound=upper,full_key_uniqueness_not_inferred_from_family_count=True,partial_families_may_overlap=True,plaintext_wordtypes=[list(w) for w in vocabulary],observed_wordtypes=rawtypes,observed_occurrences=list(observed_occurrences),occurrence_to_wordtype=[rawtypes.index(w) for w in observed_occurrences],unused_dictionary_words_permitted=True,witnesses_not_translations_or_exhaustive_domains=True,repeated_occurrences_not_forced_to_witness_reading=True,no_native_or_semantic_claim=True)
