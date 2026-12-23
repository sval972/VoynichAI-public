"""Project needed bindings and distinguish formal codes from rendered spellings."""
from src.statistics.codeword_decodability import remainder_decision

def required_key(bindings,selected_words):
    if not isinstance(bindings,list) or any(not isinstance(p,(list,tuple)) or len(p)!=2 for p in bindings):raise ValueError('Literal binding pairs required')
    key=dict(bindings)
    if len(key)!=len(bindings) or any(type(u) is not int or u<0 or type(v) is not str or not v or len(v)>64 for u,v in key.items()) or len(set(key.values()))!=len(key):raise ValueError('Injective bounded formal bindings required')
    if not isinstance(selected_words,list) or not selected_words or any(not isinstance(w,(list,tuple)) or not w or any(type(u) is not int or u not in key for u in w) for w in selected_words):raise ValueError('Fully bound selected words required')
    needed=set(u for w in selected_words for u in w)
    return {u:key[u] for u in sorted(needed)}

def render_key(key,atom_spellings,reverse_atoms=False):
    if type(reverse_atoms) is not bool or not isinstance(key,dict) or not key or not isinstance(atom_spellings,dict):raise ValueError('Explicit key, renderer and boolean direction required')
    if any(type(u) is not int or u<0 or type(v) is not str or not v or any(c not in atom_spellings for c in v) for u,v in key.items()) or any(type(c) is not str or len(c)!=1 or type(v) is not str or not v for c,v in atom_spellings.items()):raise ValueError('Literal nonempty scalar renderer required')
    rendered={u:''.join(atom_spellings[c] for c in (v[::-1] if reverse_atoms else v)) for u,v in key.items()}
    if any(len(v)>64 for v in rendered.values()):raise ValueError('Rendered codeword bound exceeded')
    return rendered

def diagnose(key,max_states=4096):
    if not isinstance(key,dict) or not key or any(type(u) is not int or u<0 or type(v) is not str or not v or len(v)>64 for u,v in key.items()) or len(key)>64:raise ValueError('Bounded unit-tagged codebook required')
    groups={}
    for u,v in sorted(key.items()):groups.setdefault(v,[]).append(u)
    aliases=[dict(value=v,units=us) for v,us in sorted(groups.items()) if len(us)>1]
    if aliases:return dict(status='COMPLETE',uniquely_decodable=False,alias_collisions=aliases,remainder=None)
    decision=remainder_decision(list(key.values()),max_states=max_states)
    return dict(status=decision['status'],uniquely_decodable=decision['uniquely_decodable'],alias_collisions=[],remainder=decision)

def fresh_singleton_extension(key,unit_inventory,atom_alphabet):
    if not isinstance(unit_inventory,list) or len(set(unit_inventory))!=len(unit_inventory) or any(type(u) is not int or u<0 for u in unit_inventory) or not set(key)<=set(unit_inventory):raise ValueError('Distinct supplied unit inventory required')
    if not isinstance(atom_alphabet,list) or len(set(atom_alphabet))!=len(atom_alphabet) or any(type(c) is not str or len(c)!=1 for c in atom_alphabet) or any(c not in atom_alphabet for v in key.values() for c in v):raise ValueError('Distinct original scalar alphabet required')
    decision=diagnose(key)
    if decision['uniquely_decodable'] is not True:return dict(status='PARTIAL_CODE_NOT_PROVED_UD',bindings=None)
    unused=[u for u in unit_inventory if u not in key];used=set(''.join(key.values()));fresh=[c for c in atom_alphabet if c not in used]
    if len(fresh)<len(unused):return dict(status='INSUFFICIENT_FRESH_SINGLETONS',bindings=None,fresh_atoms=len(fresh),unassigned_units=len(unused))
    full=dict(key);full.update(zip(unused,fresh));assert diagnose(full)['uniquely_decodable'] is True
    return dict(status='CONCRETE_FORMAL_UD_EXTENSION',bindings=[[u,full[u]] for u in sorted(full)],added_bindings=[[u,full[u]] for u in unused],fresh_atoms_available=len(fresh),no_rendered_or_physical_readability_claim=True)
