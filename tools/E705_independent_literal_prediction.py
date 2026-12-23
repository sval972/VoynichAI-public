from itertools import permutations

def direct_forecast(units,keys,alphabet,mode):
    scope=sorted(keys[0]);new=sorted(set(units)-set(scope));completions=[]
    for key in keys:
        remaining=sorted(set(alphabet)-set(key.values()));options=[]
        for values in permutations(remaining,len(new)):options.append({**key,**dict(zip(new,values,strict=True))})
        assert options;completions.append(options)
    force=mode=='SINGLE_REMAINDER_EXTENSION' and len(new)==1 and all(len(c)==1 for c in completions);records=[];certificates=[]
    if force:
        for i,options in enumerate(completions):certificates.append(dict(saved_key_index=i,newly_observed_unit=new[0],only_unused_character=options[0][new[0]],conditional_on_complete_alphabet_and_injectivity=True))
    for pos,u in enumerate(units):
        values=[key[u] for key in keys] if u in scope else [options[0][u] for options in completions] if force else [];choices=sorted(set(values))
        if not values:status='ABSTAIN_UNSEEN_UNIT';value=None
        elif len(choices)==1:status='EMIT';value=choices[0]
        else:status='AMBIGUOUS_SAVED_KEYS';value=None
        records.append(dict(position=pos,unit=u,status=status,emitted_character=value,saved_key_consensus_values=choices))
    return dict(mode=mode,positions=records,original_frozen_observed_units=scope,new_input_units=new,forced_extensions=certificates,saved_key_count=len(keys),complete_plaintext_alphabet_supplied=True,no_source_or_target_labels_received=True,no_refitting_or_majority_choice=True,no_unobserved_cipher_padding=True,global_true_key_not_established=True)
