"""Literal native candidate grouping with explicit unknown historical truth."""
def group_unknown(solutions,status):
    if status not in ['COMPLETE','CENSORED']:raise ValueError('Explicit search status required')
    groups={}
    for i,s in enumerate(solutions):groups.setdefault(tuple(s['plaintext_words']),[]).append(i)
    rows=[dict(plaintext_words=list(words),solution_indices=indices,key_count=len(indices)) for words,indices in sorted(groups.items())]
    return dict(status=status,keys_found=len(solutions),reading_groups_found=len(groups),groups=rows,historical_truth='UNKNOWN',classification='CENSORED' if status=='CENSORED' else 'NO_FIT' if not groups else 'MODEL_UNIQUE_READING' if len(groups)==1 else 'MODEL_AMBIGUOUS_READINGS',model_unique_key=status=='COMPLETE' and len(solutions)==1,model_unique_reading=status=='COMPLETE' and len(groups)==1,historical_reading_certified=False,counts_lower_bounds_if_censored=status=='CENSORED')
