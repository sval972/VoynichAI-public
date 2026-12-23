"""Consensus prediction from saved observed maps; conditional one-unit extension."""
def forecast_literals(units,keys,alphabet,mode):
    modes=['OBSERVED_ONLY','SINGLE_REMAINDER_EXTENSION']
    if mode not in modes:raise ValueError('Declared forecast mode required')
    if not isinstance(units,list) or not units or any(not isinstance(u,str) or not u for u in units):raise ValueError('Nonempty explicit units required')
    if not isinstance(alphabet,list) or not alphabet or len(set(alphabet))!=len(alphabet) or any(not isinstance(c,str) or len(c)!=1 for c in alphabet):raise ValueError('Explicit unique character alphabet required')
    if not isinstance(keys,list) or not keys or any(not isinstance(k,dict) or not k for k in keys):raise ValueError('Nonempty saved observed keys required')
    scope=set(keys[0])
    for key in keys:
        if set(key)!=scope or any(not isinstance(u,str) or not u for u in key) or any(not isinstance(c,str) or len(c)!=1 or c not in alphabet for c in key.values()) or len(set(key.values()))!=len(key):raise ValueError('Same observed scope and injective one-letter values required')
    new=sorted(set(units)-scope)
    if len(scope|set(units))>len(alphabet):raise ValueError('No injective extension fits input alphabet')
    extended=[dict(k) for k in keys];certificates=[]
    if mode=='SINGLE_REMAINDER_EXTENSION' and len(new)==1:
        for i,key in enumerate(extended):
            remaining=set(alphabet)-set(key.values())
            if len(remaining)==1:
                value=next(iter(remaining));key[new[0]]=value;certificates.append(dict(saved_key_index=i,newly_observed_unit=new[0],only_unused_character=value,conditional_on_complete_alphabet_and_injectivity=True))
    predictions=[]
    for i,u in enumerate(units):
        values=[key.get(u) for key in extended];choices=sorted({c for c in values if c is not None})
        if any(c is None for c in values):status='ABSTAIN_UNSEEN_UNIT';value=None
        elif len(choices)==1:status='EMIT';value=choices[0]
        else:status='AMBIGUOUS_SAVED_KEYS';value=None
        predictions.append(dict(position=i,unit=u,status=status,emitted_character=value,saved_key_consensus_values=choices))
    return dict(mode=mode,positions=predictions,original_frozen_observed_units=sorted(scope),new_input_units=new,forced_extensions=certificates,saved_key_count=len(keys),complete_plaintext_alphabet_supplied=True,no_source_or_target_labels_received=True,no_refitting_or_majority_choice=True,no_unobserved_cipher_padding=True,global_true_key_not_established=True)
