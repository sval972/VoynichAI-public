"""Conservative proof transfer for unchanged codes with added positive evidence.

Completed negative premises require a caller-bound source/audit identity. The
adapter authenticates neither that source nor the original solver decision.
Failed witness extension and prior UNKNOWN never establish impossibility.
"""
import math
from src.statistics.codeword_decodability import remainder_decision

FIELDS={'plaintext_words','observed_option_groups','unit_inventory','atom_alphabet','max_codeword_length'}
FAMILIES={'ORDINARY','FORMAL_UD'}

def _validate(spec,queries):
    if not isinstance(spec,dict) or set(spec)!=FIELDS:raise ValueError('Exact qualified model fields required')
    units=spec['unit_inventory'];alphabet=spec['atom_alphabet'];words=spec['plaintext_words'];groups=spec['observed_option_groups'];length=spec['max_codeword_length']
    if not isinstance(units,list) or not 1<=len(units)<=64 or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units):raise ValueError('Bounded distinct integer units required')
    if not isinstance(alphabet,list) or not 1<=len(alphabet)<=4096 or len(set(alphabet))!=len(alphabet) or any(type(c) is not str or len(c)!=1 or 0xd800<=ord(c)<=0xdfff for c in alphabet):raise ValueError('Distinct scalar alphabet required')
    if type(length) is not int or not 1<=length<=8 or sum(len(alphabet)**n for n in range(1,length+1))>2**31:raise ValueError('Qualified code bound/domain required')
    if not isinstance(words,list) or len(words)>4096 or any(not isinstance(w,list) or not 1<=len(w)<=128 or any(type(u) is not int or u not in units for u in w) for w in words):raise ValueError('Qualified literal dictionary required')
    if not isinstance(groups,list) or len(groups)>128 or any(not isinstance(g,list) or not 1<=len(g)<=1024 or any(type(raw) is not str or not 1<=len(raw)<=128 or not set(raw)<=set(alphabet) for raw in g) for g in groups) or sum(map(len,groups))>4096:raise ValueError('Qualified ORgroups required')
    ws=set(map(tuple,words));raws={r for g in groups for r in g}
    if not isinstance(queries,(list,tuple)) or len(queries)>128 or any(not isinstance(q,(list,tuple)) or len(q)!=2 or not isinstance(q[0],(list,tuple)) or any(type(u) is not int for u in q[0]) or tuple(q[0]) not in ws or type(q[1]) is not str or q[1] not in raws for q in queries):raise ValueError('Qualified positive word/raw equations required')

def _domain(s):return sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1))
def _fresh(s):return sorted(set(s['atom_alphabet'])-{c for g in s['observed_option_groups'] for raw in g for c in raw})
def _UD(key):return not key or remainder_decision(list(key.values()))['uniquely_decodable'] is True

def _positive(spec,queries,key):
    words=sorted(set(map(tuple,spec['plaintext_words'])));encoded={}
    for i,word in enumerate(words):
        if set(word)<=set(key):encoded.setdefault(''.join(key[u] for u in word),[]).append(i)
    certain=[[[j,i] for j,raw in enumerate(sorted(set(group),key=lambda r:(len(r),r))) for i in encoded.get(raw,[])] for group in spec['observed_option_groups']]
    if not all(certain) or any(not set(word)<=set(key) or ''.join(key[u] for u in word)!=raw for word,raw in queries):return None
    needed={u for group in certain for u in words[group[0][1]]}|{u for word,raw in queries for u in word};projected={u:key[u] for u in sorted(needed)};certain=[[[j,i] for j,raw in enumerate(sorted(set(group),key=lambda r:(len(r),r))) for i,word in enumerate(words) if set(word)<=needed and ''.join(projected[u] for u in word)==raw] for group in spec['observed_option_groups']];assert all(certain);unused=[u for u in spec['unit_inventory'] if u not in projected]
    return dict(bindings=[[u,projected[u]] for u in sorted(projected)],unassigned_units=unused,full_completion_count=math.perm(_domain(spec)-len(projected),len(unused)),certain_option_lexical_witness_indices=certain,incidental_model_bindings_removed=True,one_partial_existence_witness_not_reading_domains=True)

def derive_extension(old_spec,new_spec,old_queries,new_queries,old_status,old_family,target_family,premise_id,old_witness=None):
    _validate(old_spec,old_queries);_validate(new_spec,new_queries)
    if old_family not in FAMILIES or target_family not in FAMILIES or old_status not in ['POSSIBLE','IMPOSSIBLE','UNKNOWN_CENSORED'] or type(premise_id) is not str or not 1<=len(premise_id)<=256:raise ValueError('Explicit qualified status/families/premise identity required')
    if ('FORMAL_UD' in [old_family,target_family]) and old_spec['max_codeword_length']>2:raise ValueError('This formalUD transfer scope is length1/2only')
    if any(old_spec[k]!=new_spec[k] for k in FIELDS-{'observed_option_groups'}):raise ValueError('Changed dictionary/inventory/alphabet/code bound is not this extension')
    n=len(old_spec['observed_option_groups'])
    if new_spec['observed_option_groups'][:n]!=old_spec['observed_option_groups'] or not {(tuple(w),r) for w,r in old_queries}<={(tuple(w),r) for w,r in new_queries}:raise ValueError('Exact group prefix and retained old equations required')
    base=dict(premise_id=premise_id,premise_status=old_status,premise_family=old_family,target_family=target_family,no_fresh_solver_call=True,no_language_or_translation_claim=True)
    def finish(status,reason,w=None):return dict(**base,status=status,reason=reason,witness=w,negative_certificate=dict(rule='ADDED_POSITIVE_CONSTRAINTS',ordinary_negative_implies_formal_UD_negative=old_family=='ORDINARY' and target_family=='FORMAL_UD') if status=='IMPOSSIBLE' else None)
    if old_status!='POSSIBLE' and old_witness is not None:raise ValueError('Nonpositive premise cannot supply a positive witness')
    if old_status=='IMPOSSIBLE':
        if old_family=='FORMAL_UD' and target_family=='ORDINARY':return finish('NEEDS_SEARCH','STRONGER_FAMILY_NEGATIVE_NOT_AN_ORDINARY_NEGATIVE')
        if old_family=='FORMAL_UD' and len(_fresh(old_spec))<len(old_spec['unit_inventory']):return finish('NEEDS_SEARCH','OUTSIDE_QUALIFIED_FORMAL_UD_NEGATIVE_PREMISE_SCOPE')
        return finish('IMPOSSIBLE','COMPLETED_NEGATIVE_PREFIX_EXTENSION')
    if old_status=='UNKNOWN_CENSORED':return finish('NEEDS_SEARCH','PRIOR_UNKNOWN_IS_NOT_A_NEGATIVE')
    if old_witness is None:return finish('NEEDS_SEARCH','POSITIVE_PREMISE_WITHOUT_LITERAL_KEY')
    if not isinstance(old_witness,dict) or not isinstance(old_witness.get('bindings'),list) or any(not isinstance(p,(list,tuple)) or len(p)!=2 or type(p[0]) is not int or p[0] not in old_spec['unit_inventory'] or type(p[1]) is not str or not 1<=len(p[1])<=old_spec['max_codeword_length'] or not set(p[1])<=set(old_spec['atom_alphabet']) for p in old_witness['bindings']):raise ValueError('Literal original key required')
    key=dict(old_witness['bindings'])
    if len(key)!=len(old_witness['bindings']) or len(set(key.values()))!=len(key) or _domain(old_spec)<len(old_spec['unit_inventory']) or _positive(old_spec,old_queries,key) is None:raise ValueError('Invalid old positive certificate')
    if old_family=='FORMAL_UD' and (not _UD(key) or len(_fresh(old_spec))<len(old_spec['unit_inventory'])-len(key)):raise ValueError('Old formalUDpartial key lacks qualified fresh completion')
    w=_positive(new_spec,new_queries,key)
    if w is None:return finish('NEEDS_SEARCH','THIS_WITNESS_DOES_NOT_EXTEND_NO_EXCLUSION')
    if target_family=='FORMAL_UD':
        projected=dict(w['bindings']);fresh=_fresh(new_spec);unused=w['unassigned_units']
        if not _UD(projected) or len(fresh)<len(unused):return finish('NEEDS_SEARCH','NO_CONSTRUCTIVE_FORMAL_UD_COMPLETION_FROM_THIS_KEY')
        full=dict(projected);full.update(zip(unused,fresh));assert _UD(full);w.update(formal_UD_partial_key=True,full_completion_count_is_unrestricted_positive_not_UD_count=True,fresh_singleton_UD_completion_lower_bound=math.perm(len(fresh),len(unused)),one_full_formal_UD_key=[[u,full[u]] for u in sorted(full)],UD_fresh_singleton_family_not_all_UD_keys=True)
    return finish('POSSIBLE','LITERAL_POSITIVE_EXTENSION_VERIFIED',w)
