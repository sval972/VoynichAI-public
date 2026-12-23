"""Exact positive OR-group capacity and relabeling; no UD/count isomorphism."""
import hashlib,json,math
from src.statistics.positive_encoder_alphabet_reduction import canonical_signature,reduce_alphabet
FIELDS={'plaintext_words','observed_option_groups','unit_inventory','atom_alphabet','max_codeword_length'}
def _bare(spec):
    if not isinstance(spec,dict) or set(spec)!=FIELDS:raise ValueError('Bare positive-option model only')
    groups=spec['observed_option_groups']
    if not isinstance(groups,list) or len(groups)>128 or any(not isinstance(g,list) or not g or len(g)>1024 for g in groups) or sum(map(len,groups))>4096:raise ValueError('Bounded nonempty option groups required')
    return dict(plaintext_words=spec['plaintext_words'],observed_occurrences=[raw for group in groups for raw in group],unit_inventory=spec['unit_inventory'],atom_alphabet=spec['atom_alphabet'],max_codeword_length=spec['max_codeword_length'])
def option_signature(spec,queries=()):
    old=canonical_signature(_bare(spec))
    if old is None:return None
    words=set(map(tuple,spec['plaintext_words']));raws={r for g in spec['observed_option_groups'] for r in g}
    if not isinstance(queries,(list,tuple)) or len(queries)>128 or any(not isinstance(q,(list,tuple)) or len(q)!=2 or not isinstance(q[0],(list,tuple)) or tuple(q[0]) not in words or q[1] not in raws for q in queries):raise ValueError('Existing positive word/raw queries required')
    payload=dict(flat_positive_pattern_payload=old['payload'],option_group_sizes=[len(g) for g in spec['observed_option_groups']],query_units_and_patterns=[[list(w),[old['observed_atom_ids'][c] for c in raw]] for w,raw in queries],positive_disjunction_capacity_only=True)
    digest=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return dict(sha256=digest,payload=payload,observed_atom_ids=old['observed_atom_ids'],original_domain=old['original_domain'],not_full_key_count_or_global_UD_isomorphism=True)
def reduce_options(spec,queries=()):
    signature=option_signature(spec,queries);r=reduce_alphabet(_bare(spec))
    if r['status']=='ORIGINAL_CAPACITY_IMPOSSIBLE':return dict(status=r['status'],original_domain=r['original_domain'],auxiliary_model=None,auxiliary_domain=None)
    auxiliary=json.loads(json.dumps(spec));auxiliary['atom_alphabet']=r['auxiliary_model']['atom_alphabet'];assert option_signature(auxiliary,queries)['payload']==signature['payload']
    return dict(status='EQUIVALENT_POSITIVE_OPTION_EXISTENCE',original_domain=r['original_domain'],auxiliary_domain=r['auxiliary_domain'],auxiliary_model=auxiliary,removed_atoms=r['removed_atoms'],flattened_routes_only_for_atom_retention_not_conjunctive_observations=True)
def _certain(spec,key):
    words=sorted(set(map(tuple,spec['plaintext_words'])));groups=[sorted(set(g),key=lambda raw:(len(raw),raw)) for g in spec['observed_option_groups']]
    return [[[option,i] for option,raw in enumerate(group) for i,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for group in groups]
def transport_options(witness,source,target,queries=()):
    a=option_signature(source,queries);b=option_signature(target)
    if a is None or b is None or option_signature(source)['payload']!=b['payload']:raise ValueError('Same ordered positive option formula and sufficient capacities required')
    bindings=witness['bindings'];key=dict(bindings)
    if len(key)!=len(bindings) or len(set(key.values()))!=len(key) or any(type(u) is not int or u not in source['unit_inventory'] or type(v) is not str or not 1<=len(v)<=source['max_codeword_length'] or not set(v)<=set(a['observed_atom_ids']) for u,v in key.items()):raise ValueError('Observed-atom injective partial certificate required')
    certain=_certain(source,key);unused=[u for u in source['unit_inventory'] if u not in key]
    if not all(certain) or witness['certain_option_lexical_witness_indices']!=certain or witness['unassigned_units']!=unused or witness['full_completion_count']!=math.perm(a['original_domain']-len(key),len(unused)):raise ValueError('Positive group/capacity witness mismatch')
    if any(not set(word)<=set(key) or ''.join(key[u] for u in word)!=raw for word,raw in queries):raise ValueError('Shared query must be fully bound')
    reverse={i:c for c,i in b['observed_atom_ids'].items()};rename={c:reverse[i] for c,i in a['observed_atom_ids'].items()};mapped={u:''.join(rename[c] for c in v) for u,v in key.items()};target_certain=_certain(target,mapped);mapped_queries=[[list(w),''.join(rename[c] for c in raw)] for w,raw in queries];assert all(target_certain) and all(''.join(mapped[u] for u in word)==raw for word,raw in mapped_queries)
    return dict(bindings=[[u,mapped[u]] for u in sorted(mapped)],unassigned_units=unused,full_completion_count=math.perm(b['original_domain']-len(mapped),len(unused)),certain_option_lexical_witness_indices=target_certain,transported_queries=mapped_queries,atom_bijection=[[c,rename[c]] for c in a['observed_atom_ids']],source_completion_count=witness['full_completion_count'],not_full_key_count_or_global_UD_isomorphism=True)
