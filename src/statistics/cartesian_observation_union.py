"""Exact union of a complete Cartesian family of fixed-prefix observations.

All other literal model fields stay identical. This is distributivity over
shared keys, not alphabet reduction, source merging or additive key counts.
"""
import copy,math
FIELDS={'plaintext_words','observed_option_groups','unit_inventory','atom_alphabet','max_codeword_length'}

def unite_cartesian(models,varying_groups):
    if not isinstance(models,(list,tuple)) or not 1<=len(models)<=1024 or type(varying_groups) is not int or not 0<=varying_groups<=8:raise ValueError('Bounded nonempty model family and prefix count required')
    if any(not isinstance(s,dict) or set(s)!=FIELDS for s in models):raise ValueError('Exact unrestricted positive-option models required')
    first=models[0];groups=first['observed_option_groups']
    if not isinstance(groups,list) or not varying_groups<=len(groups)<=128:raise ValueError('Qualified prefix/group count required')
    for s in models:
        if any(s[k]!=first[k] for k in FIELDS-{'observed_option_groups'}) or len(s['observed_option_groups'])!=len(groups) or s['observed_option_groups'][varying_groups:]!=groups[varying_groups:]:raise ValueError('Dictionary/inventory/alphabet/bound and nonvarying tail must be literally identical')
        if any(not isinstance(g,list) or not g or any(type(raw) is not str or not raw for raw in g) for g in s['observed_option_groups']) or any(len(g)!=1 for g in s['observed_option_groups'][:varying_groups]):raise ValueError('Every varying member group must be one literal raw option')
    prefixes=[tuple(s['observed_option_groups'][i][0] for i in range(varying_groups)) for s in models]
    if len(set(prefixes))!=len(prefixes):raise ValueError('Duplicate cells require explicit provenance handling, not silent deduplication')
    options=[]
    for i in range(varying_groups):options.append(list(dict.fromkeys(row[i] for row in prefixes)))
    if math.prod(map(len,options))!=len(prefixes):raise ValueError('Incomplete Cartesian cells would introduce untested cross combinations')
    result=copy.deepcopy(first);result['observed_option_groups']=options+copy.deepcopy(groups[varying_groups:])
    if sum(map(len,result['observed_option_groups']))>4096 or any(len(g)>1024 for g in result['observed_option_groups']):raise ValueError('Union outside qualified positive-option size bounds')
    A=len(first['atom_alphabet']);L=first['max_codeword_length'];D=sum(A**n for n in range(1,L+1))
    return dict(status='EXACT_COMPLETE_CARTESIAN_MODEL_UNION',union_model=result,varying_groups=varying_groups,option_counts=list(map(len,options)),member_prefix_routes=[list(row) for row in prefixes],member_count=len(models),original_domain=D,shared_global_key_predicates_distribute_over_union=True,member_full_key_counts_not_additive=True,positive_witness_only_supports_literal_compatible_members=True)
