"""Fixed observations/lexicon interventions on the frozen connected control."""
def evidence_inputs(words,codebooks):
    if len(words)!=4 or len(set(map(tuple,words)))!=4 or set(u for w in words for u in w)!=set(range(8)) or any(not 2<=len(w)<=3 for w in words):raise ValueError('Exact four-word eight-unit candidate required')
    cases=[];truth=[]
    for encoder,bindings in codebooks:
        key=dict(bindings)
        if set(key)!=set(range(8)) or len(bindings)!=8 or len(set(key.values()))!=8:raise ValueError('Exact injective generator required')
        generated=[''.join(key[u] for u in w) for w in words]
        if len(set(generated))!=4:raise ValueError('Registered distinct-image control required; no replacement')
        for arm in ['FOUR_OBSERVED','REMOVE_FIRST_TRUE_WORD','ADD_ONE_ATOM_WORD']:
            lexicon=words if arm!='REMOVE_FIRST_TRUE_WORD' else words[1:]
            raw=sorted(set(generated+(['0'] if arm=='ADD_ONE_ATOM_WORD' else [])));raw+=raw[:1];i=len(cases)
            cases.append(dict(case_id=i,encoder=encoder,arm=arm,plaintext_words=lexicon,observed_occurrences=raw,unit_inventory=list(range(8)),atom_alphabet=['0','1'],max_codeword_length=7))
            truth.append(dict(case_id=i,actual_key=bindings,generated_images=generated,actual_word_units=words))
    return dict(solver_inputs=cases,audit_truth=truth)
