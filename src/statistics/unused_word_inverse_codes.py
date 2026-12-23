"""Finite inverse-code model allowing unused lexicon words, with explicit full keys.

The plaintext inventory and finite codeword domain are supplied assumptions.
"""
import itertools,math
from src.statistics.partial_dictionary_relaxation import DictionaryRelaxation

def infer(plaintext_words,observed_occurrences,unit_inventory,atom_alphabet,max_codeword_length=2,max_nodes=10000,max_keys=256,max_gate_calls=100000):
    if not isinstance(unit_inventory,(list,tuple)) or not unit_inventory or len(unit_inventory)>64 or any(type(u) is not int or u<0 for u in unit_inventory) or len(set(unit_inventory))!=len(unit_inventory):raise ValueError('Distinct supplied nonnegative plaintext-unit inventory required')
    if not isinstance(atom_alphabet,(list,tuple)) or not atom_alphabet or any(type(a) is not str or len(a)!=1 for a in atom_alphabet) or len(set(atom_alphabet))!=len(atom_alphabet):raise ValueError('Distinct literal one-codepoint atom alphabet required')
    if type(max_codeword_length) is not int or not 1<=max_codeword_length<=8 or any(type(v) is not int or v<1 for v in [max_nodes,max_keys,max_gate_calls]):raise ValueError('Positive bounded search controls required')
    units=list(unit_inventory);alphabet=sorted(atom_alphabet);allowed=set(units)
    if not isinstance(plaintext_words,(list,tuple)) or any(not isinstance(row,(list,tuple)) or not row or any(type(u) is not int or u not in allowed for u in row) for row in plaintext_words):raise ValueError('Literal nonempty unit-word sequences within inventory required')
    if not isinstance(observed_occurrences,(list,tuple)) or any(type(w) is not str or not w or len(w)>128 or any(c not in alphabet for c in w) for w in observed_occurrences):raise ValueError('Literal nonempty atom words within supplied alphabet required')
    count=sum(len(alphabet)**n for n in range(1,max_codeword_length+1))
    if count>4096:raise ValueError('Materialized codeword domain exceeds qualified bound')
    words=sorted(set(tuple(row) for row in plaintext_words));rawtypes=sorted(set(observed_occurrences));occurrence_indices=[rawtypes.index(w) for w in observed_occurrences];values=[''.join(p) for n in range(1,max_codeword_length+1) for p in itertools.product(alphabet,repeat=n)];gates={raw:DictionaryRelaxation([raw],max_codeword_length,1000) for raw in rawtypes};keys=[];profiles=[];nodes=0;calls=0;pruned=0;censored=False
    def possible(key):
        nonlocal calls,censored
        for raw in rawtypes:
            found=False
            for word in words:
                if calls>=max_gate_calls:censored=True;return None
                calls+=1
                if gates[raw].check(word,key)['classification']=='POSSIBLE_RELAXED':found=True;break
            if not found:return False
        return True
    stack=[{}] if len(units)<=len(values) else []
    while stack and not censored:
        if nodes>=max_nodes:censored=True;break
        key=stack.pop();nodes+=1;feasible=possible(key)
        if feasible is None:break
        if not feasible:pruned+=1;continue
        if len(key)==len(units):
            image=[''.join(key[u] for u in word) for word in words];domains=[[i for i,value in enumerate(image) if value==raw] for raw in rawtypes];assert all(domains);keys.append([[u,key[u]] for u in sorted(key)]);sizes=[len(domains[i]) for i in occurrence_indices];profiles.append(dict(domain_plain_word_indices=domains,occurrence_domain_sizes=sizes,conditional_occurrence_reading_vectors=math.prod(sizes)))
            if len(keys)>=max_keys:censored=True;break
            continue
        unit=units[len(key)];used=set(key.values())
        for value in reversed(values):
            if value not in used:new=dict(key);new[unit]=value;stack.append(new)
    return dict(status='CENSORED' if censored else 'COMPLETE',keys=keys,key_profiles=profiles,model_unique_key=not censored and len(keys)==1,nodes=nodes,gate_calls=calls,pruned_branches=pruned,plaintext_wordtypes=[list(w) for w in words],supplied_plaintext_word_rows=len(plaintext_words),observed_wordtypes=rawtypes,observed_occurrences=list(observed_occurrences),occurrence_to_wordtype=occurrence_indices,supplied_unit_inventory=units,codeword_domain=values,unused_dictionary_words_permitted=True,all_plaintext_units_assigned_in_this_finite_model=True,unobserved_key_variations_not_independent_readings=True,conditional_reading_products_ignore_grammar_and_counts=True,no_native_inventory_language_or_semantic_claim=True)
