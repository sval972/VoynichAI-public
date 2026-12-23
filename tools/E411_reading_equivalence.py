"""Separate literal output ambiguity from code-key ambiguity; no semantics."""
def group_readings(solutions,status,true_words):
    if status not in ['COMPLETE','CENSORED']:raise ValueError('Explicit complete/censored status required')
    if not isinstance(true_words,(list,tuple)) or not true_words or any(not isinstance(w,str) or not w for w in true_words):raise ValueError('Literal known truth required')
    groups={}
    for i,s in enumerate(solutions):
        words=s['plaintext_words']
        if len(words)!=len(true_words) or any(not isinstance(w,str) or not w for w in words):raise ValueError('Full literal reading required')
        groups.setdefault(tuple(words),[]).append(i)
    truth=tuple(true_words);records=[dict(plaintext_words=list(words),solution_indices=indices,key_count=len(indices),matches_known_truth=words==truth) for words,indices in sorted(groups.items())]
    if status=='CENSORED':classification='CENSORED'
    elif not groups:classification='NO_MATCH'
    elif len(groups)==1:classification='TRUE_UNIQUE_READING' if truth in groups else 'FALSE_UNIQUE_READING'
    else:classification='AMBIGUOUS_INCLUDING_TRUE' if truth in groups else 'AMBIGUOUS_EXCLUDING_TRUE'
    return dict(status=status,classification=classification,keys_found=len(solutions),reading_groups_found=len(groups),true_reading_found=truth in groups,unique_reading_certified=status=='COMPLETE' and len(groups)==1,unique_key_certified=status=='COMPLETE' and len(solutions)==1,multiple_keys_same_reading_groups=sum(len(v)>1 for v in groups.values()),counts_are_lower_bounds_if_censored=status=='CENSORED',groups=records)
