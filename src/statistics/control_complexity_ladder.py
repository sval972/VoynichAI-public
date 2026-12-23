"""Synthetic known encoders with nested expanded units; no native inference."""
import copy
from collections import Counter

STYLES=('PREFIX_MARKER_UD','CONCAT_SINGLETONS_NONUD')

def make_ladder_control(template,selected_words,expanded_order,head_unit,tail_units,k,style):
    fields={'plaintext_words','observed_option_groups','unit_inventory','atom_alphabet','max_codeword_length'}
    if not isinstance(template,dict) or set(template)!=fields:
        raise ValueError('Bare source template required')
    units=template['unit_inventory'];atoms=template['atom_alphabet'];words=template['plaintext_words']
    if (not isinstance(units,list) or not 17<=len(units)<=64 or len(set(units))!=len(units)
            or any(type(u) is not int or u<0 for u in units)):
        raise ValueError('Qualified distinct unit inventory required')
    if (not isinstance(atoms,list) or not len(units)+1<=len(atoms)<=4096
            or len(set(atoms))!=len(atoms) or any(type(a) is not str or len(a)!=1
            or 0xd800<=ord(a)<=0xdfff for a in atoms)):
        raise ValueError('Original scalar alphabet with one extra marker required')
    uset=set(units)
    if (not isinstance(words,list) or any(not isinstance(w,list) or not 1<=len(w)<=32
            or any(type(u) is not int or u not in uset for u in w) for w in words)):
        raise ValueError('Literal fitting vocabulary required')
    vocabulary=set(map(tuple,words))
    if (not isinstance(selected_words,list) or len(selected_words)!=42
            or any(not isinstance(w,list) or tuple(w) not in vocabulary for w in selected_words)
            or len(set(map(tuple,selected_words)))!=42):
        raise ValueError('Exactly42distinct known vocabulary words required')
    support=Counter(u for w in selected_words for u in set(w))
    if (not isinstance(expanded_order,list) or len(expanded_order)!=8
            or len(set(expanded_order))!=8 or any(type(u) is not int
            or u not in uset or support[u]<2 for u in expanded_order)):
        raise ValueError('Eight observed multiword units in fixed order required')
    if (type(head_unit) is not int or head_unit not in uset or head_unit in expanded_order
            or not isinstance(tail_units,list) or len(tail_units)!=8 or len(set(tail_units))!=8
            or any(type(u) is not int or u not in uset or u==head_unit or u in expanded_order for u in tail_units)):
        raise ValueError('Head and8tails must remain unexpanded and distinct')
    if type(k) is not int or k not in [1,2,4,8] or style not in STYLES:
        raise ValueError('Registered expansion size/style required')
    frame=[len(g) for g in template['observed_option_groups']]
    if len(frame)!=42 or Counter(frame)!={1:6,2:36}:
        raise ValueError('Exact inherited alternative frame required')
    position={u:i for i,u in enumerate(units)};key={u:atoms[position[u]] for u in units}
    for i,u in enumerate(expanded_order[:k]):
        key[u]=(atoms[len(units)]+atoms[position[u]] if style==STYLES[0]
                else atoms[position[head_unit]]+atoms[position[tail_units[i]]])
    assert len(key)==len(set(key.values()))
    raws=[''.join(key[u] for u in w) for w in selected_words]
    if any(not 1<=len(raw)<=64 for raw in raws):raise ValueError('Qualified raw bound exceeded')
    groups=[]
    for raw,n in zip(raws,frame):
        decoy=(atoms[0] if raw[0]!=atoms[0] else atoms[1])+raw[1:]
        groups.append([raw] if n==1 else [raw,decoy])
    model=copy.deepcopy(template);model['observed_option_groups']=groups;model['max_codeword_length']=2
    truth=dict(actual_key=[[u,key[u]] for u in units],intended_words=copy.deepcopy(selected_words),
               true_raws=raws,unit_lengths=[len(key[u]) for u in units],expanded_order=list(expanded_order),
               expanded_units=expanded_order[:k],head_unit=head_unit,tail_units=list(tail_units),
               style=style,k=k,ordinary_positive_by_construction=True,
               global_teacher_UD_expected=style==STYLES[0])
    return model,truth
